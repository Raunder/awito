from django.db import models
from django.urls import reverse


class Seller(models.Model):
    """Продавец, чьи контакты показываются в объявлениях."""

    name = models.CharField('Имя', max_length=100)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('Email')

    class Meta:
        verbose_name = 'Продавец'
        verbose_name_plural = 'Продавцы'

    def __str__(self):
        return self.name


class Listing(models.Model):
    """Частное объявление о продаже вещи."""

    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    price = models.DecimalField('Цена, ₽', max_digits=10, decimal_places=2)
    seller = models.ForeignKey(
        Seller,
        on_delete=models.PROTECT,
        related_name='listings',
        verbose_name='Продавец',
    )
    created_at = models.DateTimeField('Дата размещения', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Объявление'
        verbose_name_plural = 'Объявления'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('listing_detail', args=[self.pk])

    @property
    def price_display(self):
        """Цена в рублях с разделением разрядов пробелом."""
        if self.price == self.price.to_integral_value():
            formatted = f'{self.price:,.0f}'
        else:
            formatted = f'{self.price:,.2f}'
        return formatted.replace(',', '\u00a0') + '\u00a0₽'
