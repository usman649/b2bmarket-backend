from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from apps.product.api.v1.serializers.attribute import (
    AttributeCreateUpdateSerializer,
    AttributeListSerializer,
    AttributeOptionCreateUpdateSerializer,
    AttributeOptionListSerializer,
)
from apps.product.api.v1.services.attribute import (
    AttributeOptionService,
    AttributeService,
)


class AttributeCreateListView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: AttributeListSerializer},
        tags=["Attributes"],
        operation_description="Attributes list",
    )
    def get(self, request, *args, **kwargs):
        return AttributeService(request=request).get_attributes(*args, **kwargs)

    @swagger_auto_schema(
        responses={200: AttributeListSerializer},
        request_body=AttributeCreateUpdateSerializer,
        tags=["Attributes"],
        operation_description="Attributes create",
    )
    def post(self, request, *args, **kwargs):
        return AttributeService(request=request).create_attribute(*args, **kwargs)


class AttributeDetailUpdateDeleteView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: AttributeListSerializer},
        tags=["Attributes"],
        operation_description="Attribute detail ",
    )
    def get(self, request, *args, **kwargs):
        return AttributeService(request=request).get_attribute(*args, **kwargs)

    @swagger_auto_schema(
        tags=["Attributes"],
        operation_description="Attribute delete",
    )
    def delete(self, request, *args, **kwargs):
        return AttributeService(request=request).delete_attribute(*args, **kwargs)

    @swagger_auto_schema(
        responses={200: AttributeListSerializer},
        request_body=AttributeCreateUpdateSerializer,
        tags=["Attributes"],
        operation_description="Attribute update",
    )
    def patch(self, request, *args, **kwargs):
        return AttributeService(request=request).update_attribute(*args, **kwargs)


class AttributeOptionCreateListView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: AttributeOptionListSerializer},
        tags=["Attribute Options"],
        operation_description="Attributes Option list",
    )
    def get(self, request, *args, **kwargs):
        return AttributeOptionService(request=request).get_attribute_options(
            *args, **kwargs
        )

    @swagger_auto_schema(
        responses={200: AttributeOptionListSerializer},
        request_body=AttributeOptionCreateUpdateSerializer,
        tags=["Attribute Options"],
        operation_description="Attributes Option create",
    )
    def post(self, request, *args, **kwargs):
        return AttributeOptionService(request=request).create_attribute_option(
            *args, **kwargs
        )


class AttributeOptionDetailUpdateDeleteView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: AttributeOptionListSerializer},
        tags=["Attribute Options"],
        operation_description="Attribute Option detail",
    )
    def get(self, request, *args, **kwargs):
        return AttributeOptionService(request=request).get_attribute_option(
            *args, **kwargs
        )

    @swagger_auto_schema(
        tags=["Attribute Options"],
        operation_description="Attribute Option delete",
    )
    def delete(self, request, *args, **kwargs):
        return AttributeOptionService(request=request).delete_attribute_option(
            *args, **kwargs
        )

    @swagger_auto_schema(
        responses={200: AttributeOptionListSerializer},
        request_body=AttributeOptionCreateUpdateSerializer,
        tags=["Attribute Options"],
        operation_description="Attribute Option update",
    )
    def patch(self, request, *args, **kwargs):
        return AttributeOptionService(request=request).update_attribute_option(
            *args, **kwargs
        )
