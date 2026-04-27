from rest_framework import status

from apps.core.exceptions import ObjectNotFoundException
from apps.core.services import BaseService
from apps.order.api.v1.repositories.order import OrderRepository
from apps.order.api.v1.serializers.order import (
    OrderCreateUpdateSerializer,
    OrderListSerializer,
)


class OrderService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = OrderRepository()

    def get_all_orders(self):
        orders = self.db.get_all(query_params=self.request.query_params)
        return self.get_paginated_response(orders, OrderListSerializer)

    def get_order(self, pk):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException("Order not found")
        return self.get_response(order, OrderListSerializer)

    def create_order(self):
        serializer = OrderCreateUpdateSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        order = self.db.create(self.request.user, serializer.validated_data)
        return self.get_response(
            order, OrderListSerializer, status_code=status.HTTP_201_CREATED
        )

    def update_order(self, pk):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException("Order not found")

        serializer = OrderCreateUpdateSerializer(data=self.request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        updated_order = self.db.update(order, serializer.validated_data)
        return self.get_response(updated_order, OrderListSerializer)

    def delete_order(self, pk):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException("Order not found")

        self.db.delete(order)
        return self.get_response(None, status_code=status.HTTP_204_NO_CONTENT)
