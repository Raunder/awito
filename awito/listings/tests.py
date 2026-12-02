from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Listing, Seller


class ListingPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.seller = Seller.objects.create(
            name='Тестовый продавец',
            phone='+7 (900) 000-00-00',
            email='test@example.com',
        )
        cls.listing = Listing.objects.create(
            title='Тестовое объявление',
            description='Подробное описание тестовой вещи.',
            price=Decimal('1500.00'),
            seller=cls.seller,
        )

    def test_list_page_shows_title_price_and_date(self):
        response = self.client.get(reverse('listing_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовое объявление')
        self.assertContains(response, '1\u00a0500\u00a0₽')
        self.assertContains(response, self.listing.created_at.strftime('%d.%m.%Y'))

    def test_detail_page_shows_description_and_contacts(self):
        response = self.client.get(self.listing.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Подробное описание тестовой вещи.')
        self.assertContains(response, self.seller.name)
        self.assertContains(response, self.seller.phone)
        self.assertContains(response, self.seller.email)

    def test_detail_page_returns_404_for_unknown_listing(self):
        response = self.client.get(reverse('listing_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_rules_page_is_available(self):
        response = self.client.get(reverse('rules'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Правила сайта')

    def test_price_display_groups_thousands(self):
        self.assertEqual(self.listing.price_display, '1\u00a0500\u00a0₽')
