from django.db import transaction
from rest_framework import status

from apps.authentication.models import User
from apps.company.models import CompanyMember
from apps.core.exceptions import ObjectNotFoundException
from apps.core.services import BaseService
from apps.product.api.v1.repositories.constructors import ConstructorRepository
from apps.product.api.v1.serializers.constructors import (
    ConstructorReviewSerializer,
    ProductConstructorCreateUpdateSerializer,
    ProductConstructorListSerializer,
    VariantConstructorCreateUpdateSerializer,
    VariantConstructorListSerializer,
)
from apps.product.models import (
    Characteristic,
    Product,
    ProductAttributeValue,
    ProductConstructor,
    Variant,
    VariantMedia,
)


class ConstructorService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = ConstructorRepository()

    def _get_membership(self):
        membership = (
            CompanyMember.objects.select_related("company")
            .filter(user=self.request.user)
            .first()
        )
        if not membership:
            raise ObjectNotFoundException(message="No company related to this user")
        return membership

    def list_constructors(self, *args, **kwargs):
        user = self.request.user
        if user.role in (
            User.Roles.ADMIN,
            User.Roles.SUPER_ADMIN,
            User.Roles.MODERATOR,
        ):
            constructors = self.db.get_product_constructors()
        else:
            membership = self._get_membership()
            constructors = self.db.get_product_constructors(company=membership.company)
        return self.get_paginated_response(
            constructors,
            ProductConstructorListSerializer,
            context={"request": self.request},
        )

    def create_constructor(self, *args, **kwargs):
        membership = self._get_membership()
        serializer = ProductConstructorCreateUpdateSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.validated_data.pop("owner", None)
        constructor = serializer.save(
            owner=membership.company, status=ProductConstructor.Status.DRAFT
        )
        return self.get_response_object(
            constructor,
            ProductConstructorListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def create_variant_constructor(self, *args, **kwargs):
        serializer = VariantConstructorCreateUpdateSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        variant_constructor = serializer.save()
        return self.get_response_object(
            variant_constructor,
            VariantConstructorListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def list_draft_constructors(self, *args, **kwargs):
        constructors = self.db.get_pending_constructors()
        return self.get_paginated_response(
            constructors,
            ProductConstructorListSerializer,
            context={"request": self.request},
        )

    def review_constructor(self, *args, **kwargs):
        constructor = self.db.get_product_constructor(constructor_id=kwargs.get("id"))
        serializer = ConstructorReviewSerializer(
            data=self.request.data,
            instance=constructor,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()

        if updated.status == ProductConstructor.Status.ACCEPTED:
            self._create_product_from_constructor(updated)

        return self.get_response_object(
            updated,
            ProductConstructorListSerializer,
            context={"request": self.request},
        )

    @transaction.atomic
    def _create_product_from_constructor(self, constructor):
        if constructor.original_product_id:
            return

        product = Product.objects.create(
            name_uz=constructor.name_uz,
            name_ru=constructor.name_ru,
            name_en=constructor.name_en,
            owner=constructor.owner,
            category=constructor.category,
            sku=constructor.sku,
            image=constructor.image,
            product_type=constructor.product_type,
            price_type=constructor.price_type,
            price_min=constructor.price_min,
            price_max=constructor.price_max,
            moq=constructor.moq,
            moq_unit=constructor.moq_unit,
            lead_time_min=constructor.lead_time_min,
            lead_time_max=constructor.lead_time_max,
            is_active=constructor.is_active,
        )

        for vc in constructor.variant_constructors.prefetch_related(
            "variant_media_constructors",
            "attribute_value_constructors",
            "characteristic_constructors",
        ).all():
            variant = Variant.objects.create(
                product=product,
                description_uz=vc.description_uz,
                description_ru=vc.description_ru,
                description_en=vc.description_en,
                sku_variant=vc.sku_variant,
                price_override=vc.price_override,
                moq_override=vc.moq_override,
                stock_quantity=vc.stock_quantity,
                is_active=vc.is_active,
            )

            VariantMedia.objects.bulk_create(
                [
                    VariantMedia(
                        user=m.user,
                        product_variant=variant,
                        file=m.file,
                        product_media_type=m.media_type,
                    )
                    for m in vc.variant_media_constructors.all()
                ]
            )

            ProductAttributeValue.objects.bulk_create(
                [
                    ProductAttributeValue(
                        product=variant,
                        attribute=a.attribute,
                        attribute_value=a.attribute_value,
                    )
                    for a in vc.attribute_value_constructors.all()
                ]
            )

            Characteristic.objects.bulk_create(
                [
                    Characteristic(
                        product_variant=variant,
                        name=c.name,
                        value=c.value,
                    )
                    for c in vc.characteristic_constructors.all()
                ]
            )

            vc.original_variant = variant
            vc.save(update_fields=["original_variant"])

        constructor.original_product = product
        constructor.save(update_fields=["original_product"])
