from django.contrib import admin

from .models import Listing, Seller


@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email')
    search_fields = ('name', 'phone', 'email')


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'seller', 'created_at')
    list_filter = ('created_at', 'seller')
    search_fields = ('title', 'description')


admin.site.site_header = 'Доска объявлений'
admin.site.site_title = 'Доска объявлений'
admin.site.index_title = 'Управление объявлениями'
