from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from .forms import ListingForm
from .models import Listing, Seller

SORT_ORDERS = {
    'new': ('-created_at',),
    'price_asc': ('price', '-created_at'),
    'price_desc': ('-price', '-created_at'),
}

MAX_FAVORITES = 100


def _parse_price(raw_value):
    """Возвращает неотрицательную цену из GET-параметра или None."""
    if not raw_value:
        return None
    try:
        value = Decimal(raw_value.strip().replace(',', '.'))
    except (InvalidOperation, ValueError):
        return None
    if not value.is_finite() or value < 0:
        return None
    return value


class ListingListView(ListView):
    """Главная страница: поиск, фильтры, сортировка и список объявлений."""

    model = Listing
    template_name = 'listings/listing_list.html'
    context_object_name = 'listings'
    paginate_by = 6

    def get_queryset(self):
        queryset = Listing.objects.select_related('seller')

        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )

        min_price = _parse_price(self.request.GET.get('min_price'))
        if min_price is not None:
            queryset = queryset.filter(price__gte=min_price)

        max_price = _parse_price(self.request.GET.get('max_price'))
        if max_price is not None:
            queryset = queryset.filter(price__lte=max_price)

        sort = self.request.GET.get('sort', 'new')
        return queryset.order_by(*SORT_ORDERS.get(sort, SORT_ORDERS['new']))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sort = self.request.GET.get('sort', 'new')
        if sort not in SORT_ORDERS:
            sort = 'new'

        context.update({
            'search_query': self.request.GET.get('q', '').strip(),
            'min_price': self.request.GET.get('min_price', '').strip(),
            'max_price': self.request.GET.get('max_price', '').strip(),
            'sort': sort,
        })
        context['has_filters'] = bool(
            context['search_query'] or context['min_price'] or context['max_price']
        )
        return context


class ListingDetailView(DetailView):
    """Страница объявления с полным описанием и контактами продавца."""

    model = Listing
    template_name = 'listings/listing_detail.html'
    context_object_name = 'listing'

    def get_queryset(self):
        return Listing.objects.select_related('seller')


class ListingCreateView(CreateView):
    """Публикация нового объявления от имени заранее заданного продавца."""

    model = Listing
    form_class = ListingForm
    template_name = 'listings/listing_form.html'
    success_url = reverse_lazy('listing_list')

    def dispatch(self, request, *args, **kwargs):
        if not Seller.objects.exists():
            messages.error(
                request,
                'Нельзя опубликовать объявление: сначала добавьте продавца в административной панели.',
            )
            return redirect('listing_list')
        return super().dispatch(request, *args, **kwargs)

    def get_seller(self):
        return Seller.objects.first()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['seller'] = self.get_seller()
        return context

    def form_valid(self, form):
        form.instance.seller = self.get_seller()
        messages.success(self.request, 'Объявление опубликовано.')
        return super().form_valid(form)


class RulesView(TemplateView):
    """Статичная страница с правилами сайта."""

    template_name = 'listings/rules.html'


class FavoritesView(TemplateView):
    """Страница избранного; список собирается на клиенте из localStorage."""

    template_name = 'listings/favorites.html'


def favorites_data(request):
    """JSON с данными объявлений по списку идентификаторов из localStorage."""
    ids = []
    for raw_id in request.GET.get('ids', '').split(','):
        raw_id = raw_id.strip()
        if not raw_id.isdigit():
            continue
        listing_id = int(raw_id)
        if listing_id not in ids and len(ids) < MAX_FAVORITES:
            ids.append(listing_id)

    listings = {
        listing.pk: listing
        for listing in Listing.objects.filter(pk__in=ids)
    }
    items = [
        {
            'id': listing_id,
            'title': listings[listing_id].title,
            'price': listings[listing_id].price_display,
            'date': timezone.localtime(listings[listing_id].created_at).strftime('%d.%m.%Y'),
            'url': listings[listing_id].get_absolute_url(),
        }
        for listing_id in ids
        if listing_id in listings
    ]
    return JsonResponse(
        {'items': items},
        json_dumps_params={'ensure_ascii': False},
    )
