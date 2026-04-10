from django.urls import path

from apps.product.api.v1.views.cart import CartAPIView, CartUpdateDeleteAPIView
from apps.product.api.v1.views.categories import (
    CategoryBreadcrumbView,
    CategoryChildListUpdateDeleteView,
    CategoryListCreateView,
)
from apps.product.api.v1.views.favourite import FavouriteAPIView, FavouriteDeleteAPIView

urlpatterns = [
    path(
        "category/",
        CategoryListCreateView.as_view(),
        name="category-list-create",
    ),
    path(
        "category/<int:id>/",
        CategoryChildListUpdateDeleteView.as_view(),
        name="category-child-list-update-delete",
    ),
    path(
        "category/<int:id>/breadcrumb/",
        CategoryBreadcrumbView.as_view(),
        name="category-breadcrumb",
    ),
    path('favourite/',
         FavouriteAPIView.as_view(),
         name='favourite'),
    path('favourite/<int:pk>/',
         FavouriteDeleteAPIView.as_view(),
         name='favourite-delete'),
    path('cart/',
         CartAPIView.as_view(),
         name='cart'),
    path('cart/<int:pk>/',
         CartUpdateDeleteAPIView.as_view(),
         name='cart-delete'),
]

