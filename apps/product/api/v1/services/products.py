from rest_framework import status

from apps.company.models import CompanyMember
from apps.core.exceptions import ObjectNotFoundException
from apps.core.services import BaseService
from apps.product.api.v1.filters.products import (
    GlobalSearchFilter,
    ProductDynamicFilter,
    ProductFilter,
)
from apps.product.api.v1.repositories.products import ProductRepository
from apps.product.api.v1.serializers.products import (
    DraftProductSerializer,
    GlobalSearchSerializer,
    ProductCreateUpdateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
)


class ProductService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = ProductRepository()

    def get_products(self, *args, **kwargs):
        membership = (
            CompanyMember.objects.select_related("company")
            .filter(user=self.request.user)
            .first()
        )
        if not membership:
            return self.get_paginated_response([], context={"request": self.request})
        unfiltered_products = self.db.get_products(membership.company)
        filtered_products = ProductFilter(
            data=self.request.query_params,
            queryset=unfiltered_products,
            request=self.request,
        ).qs
        return self.get_paginated_response(
            filtered_products, ProductListSerializer, context={"request": self.request}
        )

    def create_product(self, *args, **kwargs):
        membership = (
            CompanyMember.objects.select_related("company")
            .filter(user=self.request.user)
            .first()
        )
        if not membership:
            raise ObjectNotFoundException(message="No company related to this user")
        serializer = ProductCreateUpdateSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        product = serializer.save(owner=membership.company)
        return self.get_response_object(
            product, ProductListSerializer, context={"request": self.request}
        )

    def get_product(self, *args, **kwargs):
        product = self.db.get_product(product_id=kwargs.get("id"))
        return self.get_response_object(
            product, ProductDetailSerializer, context={"request": self.request}
        )

    def delete_product(self, *args, **kwargs):
        product = self.db.get_product(product_id=kwargs.get("id"))
        product.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )

    def update_product(self, *args, **kwargs):
        old_product = self.db.get_product(product_id=kwargs.get("id"))
        serializer = ProductCreateUpdateSerializer(
            data=self.request.data,
            instance=old_product,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        new_product = serializer.save()
        return self.get_response_object(
            new_product, ProductListSerializer, context={"request": self.request}
        )

    def top_products(self, *args, **kwargs):
        unfiltered_products = self.db.get_products()
        filtered_product = ProductDynamicFilter(
            data=self.request.query_params,
            queryset=unfiltered_products,
            request=self.request,
        ).qs
        return self.get_response(
            filtered_product,
            ProductListSerializer,
            context={"request": self.request},
            many=True,
        )

    def get_public_product_detail(self, *args, **kwargs):
        product = self.db.get_product(product_id=kwargs.get("id"))
        return self.get_response_object(
            product, ProductDetailSerializer, context={"request": self.request}
        )

    def get_draft_products(self, *args, **kwargs):
        products = self.db.get_draft_products()
        return self.get_response(
            products, ProductListSerializer, many=True, context={"request": self.request}
        )

    def update_draft_product(self, *args, **kwargs):
        product = self.db.get_draft_product(product_id=kwargs.get("id"))
        serializer = DraftProductSerializer(
            data=self.request.data,
            instance=product,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        new_product = serializer.save()
        return self.get_response_object(
            new_product, DraftProductSerializer, context={"request": self.request}
        )

    def global_search(self, *args, **kwargs):
        items = self.db.get_all_items()

        products = GlobalSearchFilter(
            self.request.query_params,
            queryset=items["products"],
        ).qs[:5]

        categories = GlobalSearchFilter(
            self.request.query_params,
            queryset=items["categories"],
        ).qs[:5]

        companies = GlobalSearchFilter(
            self.request.query_params,
            queryset=items["companies"],
        ).qs[:5]

        return self.get_response_object(
            {
                "products": products,
                "categories": categories,
                "companies": companies,
            },
            GlobalSearchSerializer,
            context={"request": self.request},
        )
