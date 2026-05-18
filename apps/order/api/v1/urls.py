from django.urls import path

from apps.order.api.v1.views.buyer import BuyerOrderView
from apps.order.api.v1.views.company import CompanyOrderView
from apps.order.api.v1.views.order import (
    OrderConversationView,
    OrderDetailView,
    OrderListView,
)

urlpatterns = [
    path("", OrderListView.as_view(), name="order-list"),
    path("<int:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path(
        "<int:pk>/conversation/",
        OrderConversationView.as_view(),
        name="order-conversation",
    ),
    path("companies/<int:pk>/", CompanyOrderView.as_view(), name="company-order"),
    path("buyers/<int:pk>/", BuyerOrderView.as_view(), name="buyer-order"),
]
