from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Listing, Seller


class ListingPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Убираем демонстрационные данные миграции, чтобы тесты были предсказуемыми.
        Listing.objects.all().delete()
        Seller.objects.all().delete()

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
        self.assertContains(response, 'bootstrap.min.css')

    def test_detail_page_shows_description_contacts_and_favorite_button(self):
        response = self.client.get(self.listing.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Подробное описание тестовой вещи.')
        self.assertContains(response, self.seller.name)
        self.assertContains(response, self.seller.phone)
        self.assertContains(response, self.seller.email)
        self.assertContains(response, f'data-favorite-id="{self.listing.pk}"')

    def test_detail_page_returns_404_for_unknown_listing(self):
        response = self.client.get(reverse('listing_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_rules_page_is_available(self):
        response = self.client.get(reverse('rules'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Правила сайта')

    def test_price_display_groups_thousands(self):
        self.assertEqual(self.listing.price_display, '1\u00a0500\u00a0₽')

    def test_search_filters_listings(self):
        Listing.objects.create(
            title='Уникальный фотоаппарат',
            description='Плёночная камера в отличном состоянии.',
            price=Decimal('777.00'),
            seller=self.seller,
        )

        response = self.client.get(reverse('listing_list'), {'q': 'Уникальный фотоаппарат'})
        self.assertContains(response, 'Уникальный фотоаппарат')
        self.assertNotContains(response, 'Тестовое объявление')

    def test_invalid_price_filter_is_ignored(self):
        for value in ('abc', 'NaN', 'Infinity'):
            response = self.client.get(reverse('listing_list'), {'min_price': value})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'Тестовое объявление')

    def test_price_range_filters_listings(self):
        response = self.client.get(reverse('listing_list'), {'min_price': '100000'})
        self.assertNotContains(response, 'Тестовое объявление')

        response = self.client.get(reverse('listing_list'), {'max_price': '1000'})
        self.assertNotContains(response, 'Тестовое объявление')

    def test_sorting_by_price(self):
        Listing.objects.create(
            title='Дешёвая вещь',
            description='Недорого.',
            price=Decimal('100.00'),
            seller=self.seller,
        )
        Listing.objects.create(
            title='Дорогая вещь',
            description='Дорого.',
            price=Decimal('50000.00'),
            seller=self.seller,
        )

        response = self.client.get(reverse('listing_list'), {'sort': 'price_asc'})
        prices = [listing.price for listing in response.context['listings']]
        self.assertEqual(prices, sorted(prices))

    def test_pagination_preserves_search_query(self):
        for index in range(7):
            Listing.objects.create(
                title=f'test listing {index}',
                description='Описание для проверки пагинации.',
                price=Decimal('100.00') + index,
                seller=self.seller,
            )

        response = self.client.get(reverse('listing_list'), {'q': 'test'})
        self.assertContains(response, 'q=test')
        self.assertContains(response, 'page=2')

    def test_create_page_is_available(self):
        response = self.client.get(reverse('listing_create'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Подать объявление')
        self.assertContains(response, self.seller.name)

    def test_create_listing(self):
        response = self.client.post(reverse('listing_create'), {
            'title': 'Новое объявление',
            'description': 'Описание нового объявления.',
            'price': '2500.00',
        })
        self.assertRedirects(response, reverse('listing_list'))

        listing = Listing.objects.get(title='Новое объявление')
        self.assertEqual(listing.seller, self.seller)
        self.assertEqual(listing.price, Decimal('2500.00'))

    def test_create_listing_rejects_zero_price(self):
        response = self.client.post(reverse('listing_create'), {
            'title': 'Объявление с нулевой ценой',
            'description': 'Описание.',
            'price': '0',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Цена должна быть больше нуля')
        self.assertFalse(Listing.objects.filter(title='Объявление с нулевой ценой').exists())

    def test_favorites_page_is_available(self):
        response = self.client.get(reverse('favorites'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'favorites-list')
        self.assertContains(response, 'favorites.js')

    def test_favorites_data_returns_only_existing_listings(self):
        response = self.client.get(
            reverse('favorites_data'),
            {'ids': f'{self.listing.pk},999999'},
        )
        self.assertEqual(response.status_code, 200)

        items = response.json()['items']
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['id'], self.listing.pk)
        self.assertEqual(items[0]['title'], self.listing.title)
        self.assertEqual(items[0]['url'], self.listing.get_absolute_url())

    def test_favorites_data_ignores_invalid_ids(self):
        response = self.client.get(reverse('favorites_data'), {'ids': 'abc, -1, 0, 1.5'})
        self.assertEqual(response.json()['items'], [])
