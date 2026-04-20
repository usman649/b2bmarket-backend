from rest_framework import serializers

# from apps.product.api.v1.serializers.attribute_options import (
#     AttributeOptionCreateUpdateSerializer,
# )
# from apps.product.api.v1.serializers.attributes import AttributeCreateUpdateSerializer
from apps.product.models import (
    Unit,
    Variant,
)


class ProductVariantCreateUpdateSerializer(serializers.ModelSerializer):
    medias = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        write_only=True,
    )

    attributes = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        write_only=True,
    )

    class Meta:
        model = Variant
        fields = (
            "id",
            "product",
            "sku_variant",
            "price_override",
            "moq_override",
            "stock_quantity",
            "is_active",
            "medias",
            "attributes",
        )

    # def _get_product_media_type(self, file):
    #     mime, _ = mimetypes.guess_type(file.name)
    #     if mime and mime.startswith("image/"):
    #         return VariantMedia.ProductMediaType.PHOTO
    #     elif mime and mime.startswith("video/"):
    #         return VariantMedia.ProductMediaType.VIDEO
    #     raise ValidationError(
    #         message="File should be photo or video",
    #         message_key="file_should_be_photo_or_video",
    #     )

    # def _handle_medias(self, variant, files):
    #     request = self.context.get("request")
    #     for file in files:
    #         product_media_type = self._get_product_media_type(file)
    #         VariantMedia.objects.create(
    #             product_variant=variant,
    #             user=request.user,
    #             file=file,
    #             product_media_type=product_media_type,
    #         )

    # def _handle_attributes(self, variant, attributes_data):
    #     option_ids = []

    #     for attr_data in attributes_data:
    #         attribute_id = attr_data.get("attribute_id")
    #         option_id = attr_data.get("option_id")
    #         option_value = attr_data.get("option")

    #         attribute_serializer_data = {
    #             "name": attr_data.get("name"),
    #             "attribute_type": attr_data.get("attribute_type"),
    #             "unit": attr_data.get("unit"),
    #             "is_filterable": attr_data.get("is_filterable"),
    #             "categories": [variant.product.category.id],
    #         }

    #         if attribute_id:
    #             attribute = Attribute.objects.filter(id=attribute_id).first()
    #             if not attribute:
    #                 raise ObjectNotFoundException(
    #                     message=f"Attribute with id {attribute_id} not found",
    #                     message_key="attribute_not_found",
    #                 )
    #             serializer = AttributeCreateUpdateSerializer(
    #                 instance=attribute,
    #                 data=attribute_serializer_data,
    #                 partial=True,
    #                 context={"request": self.context.get("request")},
    #             )
    #             serializer.is_valid(raise_exception=True)
    #             attribute = serializer.save()
    #         elif Attribute.objects.filter(
    #             name=attr_data.get("name"),
    #             attribute_type=attr_data.get("attribute_type"),
    #             unit_id=attr_data.get("unit"),
    #         ).exists():
    #             attribute = Attribute.objects.filter(
    #                 name=attr_data.get("name"),
    #                 attribute_type=attr_data.get("attribute_type"),
    #                 unit_id=attr_data.get("unit"),
    #             ).first()
    #         else:
    #             serializer = AttributeCreateUpdateSerializer(
    #                 data=attribute_serializer_data,
    #                 context={"request": self.context.get("request")},
    #             )
    #             serializer.is_valid(raise_exception=True)
    #             attribute = serializer.save()

    #         if option_id:
    #             option = AttributeOption.objects.filter(id=option_id).first()
    #             if not option:
    #                 raise ObjectNotFoundException(
    #                     message=f"Attribute option with id {option_id} not found",
    #                     message_key="attribute_option_not_found",
    #                 )
    #             if option_value:
    #                 option_serializer = AttributeOptionCreateUpdateSerializer(
    #                     instance=option,
    #                     data={"value": option_value, "attribute": attribute.id},
    #                     partial=True,
    #                     context={"request": self.context.get("request")},
    #                 )
    #                 option_serializer.is_valid(raise_exception=True)
    #                 option_serializer.save()
    #             option_ids.append(option.id)
    #         elif option_value:
    #             option_serializer = AttributeOptionCreateUpdateSerializer(
    #                 data={"value": option_value, "attribute": attribute.id},
    #                 context={"request": self.context.get("request")},
    #             )
    #             option_serializer.is_valid(raise_exception=True)
    #             option = option_serializer.save()
    #             option_ids.append(option.id)

    #     variant.options.set(option_ids)

    # def create(self, validated_data):
    #     files = validated_data.pop("medias", [])
    #     options = validated_data.pop("options", [])
    #     attributes_data = validated_data.pop("attributes", [])

    #     variant = Variant.objects.create(**validated_data)
    #     variant.options.set(options)
    #     self._handle_medias(variant, files)

    #     if attributes_data:
    #         self._handle_attributes(variant, attributes_data)

    #     return variant

    # def update(self, instance, validated_data):
    #     files = validated_data.pop("medias", [])
    #     attributes_data = validated_data.pop("attributes", [])

    #     for attr, value in validated_data.items():
    #         setattr(instance, attr, value)
    #     instance.save()

    #     if files:
    #         instance.product_variant_medias.all().delete()
    #         self._handle_medias(instance, files)

    #     if attributes_data:
    #         instance.options.clear()
    #         self._handle_attributes(instance, attributes_data)

    #     return instance

    # def create(self, validated_data):
    #     files = validated_data.pop("medias", [])
    #     attributes_data = validated_data.pop("attributes", [])

    #     variant = Variant.objects.create(**validated_data)
    #     self._handle_medias(variant, files)

    #     if attributes_data:
    #         self._handle_attributes(variant, attributes_data)

    #     return variant


class ProductVariantListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    product = serializers.IntegerField(source="product.id")
    sku_variant = serializers.CharField()
    options = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    price_override = serializers.DecimalField(max_digits=14, decimal_places=2)
    moq_override = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()
    is_active = serializers.BooleanField()


class UnitListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.ChoiceField(choices=Unit.Unit.choices)


class UnitOfMeasureCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("id", "unit")
