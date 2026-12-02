from django import forms
from django.core.exceptions import ValidationError

from .models import Listing


class ListingForm(forms.ModelForm):
    """Форма публикации объявления. Продавец задаётся в представлении."""

    class Meta:
        model = Listing
        fields = ('title', 'description', 'price')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например, ноутбук ASUS ZenBook 14',
                'maxlength': 200,
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Состояние вещи, комплектация, причина продажи',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
            }),
        }
        help_texts = {
            'price': 'Укажите цену в рублях.',
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise ValidationError('Цена должна быть больше нуля.')
        return price
