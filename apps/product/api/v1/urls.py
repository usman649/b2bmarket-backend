from django.urls import path
from apps.product.api.v1 import views

urlpatterns = [
    path('favourite/',
         views.FavouriteAPIView.as_view(),
         name='favourite'),
    path('favourite/<int:pk>/',
         views.FavouriteDeleteAPIView.as_view(),
         name='favourite-delete'),
    path('cart/',
         views.CartAPIView.as_view(),
         name='cart'),
    path('cart/<int:pk>/',
         views.CartUpdateDeleteAPIView.as_view(),
         name='cart-delete'),
]
