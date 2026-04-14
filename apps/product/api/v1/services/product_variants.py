from rest_framework import status

from apps.core.services import BaseService
from apps.product.api.v1.repositories.product_variants import (
    ProductVariantRepository,
    UnitOfMeasureRepository,
)
from apps.product.api.v1.serializers.product_variants import (
    ProductVariantCreateUpdateSerializer,
    ProductVariantListSerializer,
    UnitOfMeasureCreateUpdateSerializer,
    UnitOfMeasureListSerializer,
)


class ProductVariantService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = ProductVariantRepository()

    def create_product_variant(self, *args, **kwargs):
        serializer = ProductVariantCreateUpdateSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        return self.get_response_object(
            product,
            ProductVariantListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def update_product_variant(self, *args, **kwargs):
        old_product_variant = self.db.get_product_variant(
            product_variant_id=kwargs.get("id")
        )
        serializer = ProductVariantCreateUpdateSerializer(
            data=self.request.data,
            instance=old_product_variant,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        new_product_variant = serializer.save()
        return self.get_response_object(
            new_product_variant,
            ProductVariantListSerializer,
            context={"request": self.request},
        )


class UnitOfMeasureService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = UnitOfMeasureRepository()

    def get_units_of_measure(self, *args, **kwargs):
        units_of_measure = self.db.get_units_of_measure()
        return self.get_paginated_response(
            units_of_measure,
            UnitOfMeasureListSerializer,
            context={"request": self.request},
        )

    def create_units_of_measure(self, *args, **kwargs):
        serializer = UnitOfMeasureCreateUpdateSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        unit_of_measure = serializer.save()
        return self.get_response_object(
            unit_of_measure,
            UnitOfMeasureListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def delete_unit_of_measure(self, *args, **kwargs):
        unit_of_measure = self.db.get_unit_of_measure(
            unit_of_measure_id=kwargs.get("id")
        )
        unit_of_measure.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )

    def update_unit_of_measure(self, *args, **kwargs):
        old_unit_of_measure = self.db.get_unit_of_measure(
            unit_of_measure_id=kwargs.get("id")
        )
        serializer = UnitOfMeasureCreateUpdateSerializer(
            data=self.request.data,
            instance=old_unit_of_measure,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        new_unit_of_measure = serializer.save()
        return self.get_response_object(
            new_unit_of_measure,
            UnitOfMeasureListSerializer,
            context={"request": self.request},
        )
