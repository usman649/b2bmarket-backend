from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.product.api.v1.serializers.values import AttributeValueListSerializer
from apps.product.api.v1.services.values import AttributeValueService


class AttributeValueListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: AttributeValueListSerializer(many=True)},
        tags=["Attribute"],
        operation_description="List of attribute values by attribute ID",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Search attribute values by value",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return AttributeValueService(request=request).get_values(*args, **kwargs)
