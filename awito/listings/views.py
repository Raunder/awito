from django.views.generic import DetailView, ListView, TemplateView

from .models import Listing


class ListingListView(ListView):
    """Главная страница со списком объявлений."""

    model = Listing
    template_name = 'listings/listing_list.html'
    context_object_name = 'listings'
    paginate_by = 6

    def get_queryset(self):
        return Listing.objects.select_related('seller')


class ListingDetailView(DetailView):
    """Страница объявления с полным описанием и контактами продавца."""

    model = Listing
    template_name = 'listings/listing_detail.html'
    context_object_name = 'listing'

    def get_queryset(self):
        return Listing.objects.select_related('seller')


class RulesView(TemplateView):
    """Статичная страница с правилами сайта."""

    template_name = 'listings/rules.html'
