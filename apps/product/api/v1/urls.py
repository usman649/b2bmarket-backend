from django.urls import path

# from apps.product.api.v1.views.attribute_options import (
#     AttributeOptionCreateListView,
#     AttributeOptionDetailUpdateDeleteView,
# )
# from apps.product.api.v1.views.attributes import (
#     AttributeCreateListView,
#     AttributeDetailUpdateDeleteView,
# )
from apps.product.api.v1.views.cart import CartAPIView, CartUpdateDeleteAPIView
from apps.product.api.v1.views.categories import (
    CategoriesPublicListView,
    CategoryBreadcrumbView,
    CategoryChildListUpdateDeleteView,
    CategoryListCreateView,
    CategoryPublicDetailView, CategoryPublicBreadcrumbView,
)
from apps.product.api.v1.views.favourite import FavouriteAPIView
from apps.product.api.v1.views.product_variants import (
    ProductVariantCreateView,
    ProductVariantUpdateView,
    UnitOfMeasureListCreateView,
    UnitOfMeasureUpdateDeleteView,
)
from apps.product.api.v1.views.products import (
    ProductDetailUpdateDeleteView,
    ProductListCreateView,
    ProductTopView,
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
        "top/",
        ProductTopView.as_view(),
        name="product-top",
    ),
    # product variants
    path(
        "variant/",
        ProductVariantCreateView.as_view(),
        name="product-variant-create",
    ),
    path(
        "variant/<int:id>/",
        ProductVariantUpdateView.as_view(),
        name="product-variant-update",
    ),
    # unit of measure
    path(
        "unit-of-measure/",
        UnitOfMeasureListCreateView.as_view(),
        name="unit-of-measure-list-create",
    ),
    path(
        "unit-of-measure/<int:id>/",
        UnitOfMeasureUpdateDeleteView.as_view(),
        name="unit-of-measure-update-delete",
    ),
    # favourite and cart
    path("favourite/", FavouriteAPIView.as_view(), name="favourite"),
    path("cart/", CartAPIView.as_view(), name="cart"),
    path(
        "cart/<int:pk>/", CartUpdateDeleteAPIView.as_view(), name="cart-delete-update"
    ),
    # attributes
    # path(
    #     "attribute/",
    #     AttributeCreateListView.as_view(),
    #     name="attribute-list",
    # ),
    # path(
    #     "attribute/",
    #     AttributeCreateListView.as_view(),
    #     name="attribute-list-create"
    # ),
    # path(
    #     "attribute/<int:id>/",
    #     AttributeDetailUpdateDeleteView.as_view(),
    #     name="attribute-update-delete",
    # ),
    # path(
    #     "attribute/option/",
    #     AttributeOptionCreateListView.as_view(),
    #     name="attribute-option-list-create",
    # ),
    # path(
    #     "attribute/option/<int:id>/",
    #     AttributeOptionDetailUpdateDeleteView.as_view(),
    #     name="attribute-option-update-delete",
    # ),
]
