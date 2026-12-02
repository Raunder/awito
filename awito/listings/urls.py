from django.urls import path

from . import views

urlpatterns = [
    path('', views.ListingListView.as_view(), name='listing_list'),
    path('listing/<int:pk>/', views.ListingDetailView.as_view(), name='listing_detail'),
    path('rules/', views.RulesView.as_view(), name='rules'),
]
