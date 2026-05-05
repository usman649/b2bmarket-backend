from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.product.api.v1.serializers.units import (
    UnitListSerializer,
)
from apps.product.api.v1.services.units import UnitService


class UnitListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: UnitListSerializer},
        tags=["Unit"],
        operation_description="Unit list",
        manual_parameters=[
            openapi.Parameter(
                name="unit",
                in_=openapi.IN_QUERY,
                description="Filter units by unit",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return UnitService(request=request).get_units(*args, **kwargs)
