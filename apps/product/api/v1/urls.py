from django.urls import path

from apps.product.api.v1.views.attributes import (
    AttributeListView,
    CategoryFilterableAttributesView,
)
from apps.product.api.v1.views.cart import CartAPIView, CartUpdateDeleteAPIView
from apps.product.api.v1.views.categories import (
    CategoriesPublicListView,
    CategoryBreadcrumbView,
    CategoryChildListUpdateDeleteView,
    CategoryListCreateView,
    CategoryPublicBreadcrumbView,
    CategoryPublicDetailView,
)
from apps.product.api.v1.views.favourite import FavouriteAPIView
from apps.product.api.v1.views.products import (
    DraftProductDetailView,
    DraftProductView,
    GlobalSearchView,
    ProductDetailUpdateDeleteView,
    ProductListCreateView,
    ProductTopView, ProductDetailView,
)
from apps.product.api.v1.views.units import (
    UnitListView,
)
from apps.product.api.v1.views.values import AttributeValueListView
from apps.product.api.v1.views.variants import (
    ProductVariantCreateView,
    ProductVariantUpdateDeleteDetailView,
)

urlpatterns = [
    # categories
    path(
        "public/categories/",
        CategoriesPublicListView.as_view(),
        name="categories-public-list",
    ),
    path(
        "public/categories/<int:id>/",
        CategoryPublicDetailView.as_view(),
        name="category-public-detail",
    ),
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
    path(
        "public/categories/<int:id>/breadcrumbs/",
        CategoryPublicBreadcrumbView.as_view(),
        name="public-category-breadcrumb",
    ),
    # products
    path("", ProductListCreateView.as_view(), name="product-list-create"),
    path(
        "<int:id>/",
        ProductDetailUpdateDeleteView.as_view(),
        name="product-detail-update-delete",
    ),
    path(
        "public/",
        ProductTopView.as_view(),
        name="product-public",
    ),
    path(
        "public/<int:id>/",
        ProductDetailView.as_view(),
        name="product-detail",
    ),
    # product variants
    path(
        "variants/",
        ProductVariantCreateView.as_view(),
        name="product-variant-create",
    ),
    path(
        "variants/<int:id>/",
        ProductVariantUpdateDeleteDetailView.as_view(),
        name="product-variant-update-delete-detail",
    ),
    path("draft/products/", DraftProductView.as_view(), name="draft-products"),
    path(
        "draft/product/<int:id>/",
        DraftProductDetailView.as_view(),
        name="draft-product-patch",
    ),
    # favourite and cart
    path("favourite/", FavouriteAPIView.as_view(), name="favourite"),
    path("cart/", CartAPIView.as_view(), name="cart"),
    path(
        "cart/<int:pk>/", CartUpdateDeleteAPIView.as_view(), name="cart-delete-update"
    ),
    # attributes
    path(
        "attributes/",
        AttributeListView.as_view(),
        name="attributes-list",
    ),
    path(
        "public/categories/<int:id>/attributes/",
        CategoryFilterableAttributesView.as_view(),
        name="public-categories-attributes",
    ),
    # units
    path(
        "units/",
        UnitListView.as_view(),
        name="unit-list",
    ),
    # attribute values
    path(
        "attributes/<int:id>/values/",
        AttributeValueListView.as_view(),
        name="attribute-values-list",
    ),
    # global search
    path(
        "global-search/",
        GlobalSearchView.as_view(),
        name="global-search",
    ),
]
