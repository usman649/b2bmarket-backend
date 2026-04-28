from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from apps.product.api.v1.serializers.attributes import (
    AttributeFilterSerializer,
    AttributeListSerializer,
)
from apps.product.api.v1.services.attributes import (
    AttributeService,
)


class AttributeListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: AttributeListSerializer},
        tags=["Attribute"],
        operation_description="Attributes list",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Search attributes by name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="category",
                in_=openapi.IN_QUERY,
                description="Filter attributes by category ID",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return AttributeService(request=request).get_attributes(*args, **kwargs)


class CategoryFilterableAttributesView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: AttributeFilterSerializer},
        tags=["Attribute"],
        operation_description="Get filterable attributes by category ID",
    )
    def get(self, request, *args, **kwargs):
        return AttributeService(request=request).get_filterable_attributes(
            *args, **kwargs
        )
