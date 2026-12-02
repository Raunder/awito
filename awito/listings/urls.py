from django.urls import path

from . import views

urlpatterns = [
    path('', views.ListingListView.as_view(), name='listing_list'),
    path('listing/add/', views.ListingCreateView.as_view(), name='listing_create'),
    path('listing/<int:pk>/', views.ListingDetailView.as_view(), name='listing_detail'),
    path('favorites/', views.FavoritesView.as_view(), name='favorites'),
    path('favorites/data/', views.favorites_data, name='favorites_data'),
    path('rules/', views.RulesView.as_view(), name='rules'),
]
