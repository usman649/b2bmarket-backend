from django.db.models import (
    Case,
    Count,
    DecimalField,
    ExpressionWrapper,
    F,
    IntegerField,
    OuterRef,
    Prefetch,
    Q,
    Subquery,
    Sum,
    Value,
    When,
)
from django.db.models.functions import Coalesce, ExtractMonth
from django.utils import timezone

from apps.chat.models import Conversation, Message
from apps.company.models import CompanyMember
from apps.order.models import Order
from apps.product.models import Product, Variant


class SellerRepository:
    def get_company_ids(self, user):
        return CompanyMember.objects.filter(
            user=user
        ).values_list("company_id", flat=True)

    def get_orders(self, user):
        return Order.objects.filter(
            items__product_variant__product__owner_id__in=self.get_company_ids(user)
        ).distinct()

    def get_revenue_orders(self, user):
        return self.get_orders(user).filter(
            status__in=[
                Order.OrderStatus.ACCEPTED,
                Order.OrderStatus.CLOSED,
            ]
        )

    def get_line_total_expression(self):
        decimal_field = DecimalField(max_digits=20, decimal_places=2)

        return ExpressionWrapper(
            Coalesce(
                F("items__price_min"),
                F("items__product_variant__price_override"),
                F("items__product_variant__product__price_min"),
                Value(0, output_field=decimal_field),
                output_field=decimal_field,
            ) * F("items__quantity"),
            output_field=decimal_field,
        )

    def get_total_revenue(self, user, queryset=None):
        decimal_field = DecimalField(max_digits=20, decimal_places=2)
        orders = queryset if queryset is not None else self.get_revenue_orders(user)

        result = orders.aggregate(
            total=Coalesce(
                Sum(self.get_line_total_expression()),
                Value(0, output_field=decimal_field),
                output_field=decimal_field,
            )
        )

        return result["total"] or 0

    def get_monthly_growth(self, user):
        today = timezone.now().date()
        current_month_start = today.replace(day=1)
        previous_month_end = current_month_start - timezone.timedelta(days=1)
        previous_month_start = previous_month_end.replace(day=1)

        current_revenue = self.get_total_revenue(
            user=user,
            queryset=self.get_revenue_orders(user).filter(
                created_at__date__gte=current_month_start
            ),
        )

        previous_revenue = self.get_total_revenue(
            user=user,
            queryset=self.get_revenue_orders(user).filter(
                created_at__date__gte=previous_month_start,
                created_at__date__lt=current_month_start,
            ),
        )

        if not previous_revenue:
            return 0

        return ((current_revenue - previous_revenue) / previous_revenue) * 100

    def get_unread_buyer_chats_count(self, user):
        return (
            Message.objects.filter(
                conversation__seller=user,
                conversation__buyer__isnull=False,
                is_read=False,
            )
            .exclude(sender=user)
            .count()
        )

    def get_dispatch_due_today_count(self, user):
        today = timezone.now().date()

        return self.get_revenue_orders(user).filter(
            deadline__date=today
        ).count()

    def get_confirmed_orders_count(self, user):
        return self.get_revenue_orders(user).count()

    def get_buyers_count(self, user):
        return self.get_orders(user).values_list(
            "buyer_id",
            flat=True,
        ).distinct().count()

    def get_rfq_stats(self, user):
        rfq_orders = self.get_orders(user).filter(
            order_type=Order.OrderType.RFQ
        )

        total_rfqs = rfq_orders.count()

        won_rfqs = rfq_orders.filter(
            status__in=[
                Order.OrderStatus.ACCEPTED,
                Order.OrderStatus.CLOSED,
            ]
        ).count()

        rfq_win_rate = 0
        if total_rfqs:
            rfq_win_rate = (won_rfqs / total_rfqs) * 100

        return {
            "total_rfqs": total_rfqs,
            "won_rfqs": won_rfqs,
            "rfq_win_rate": rfq_win_rate,
        }

    def get_revenue_momentum(self, user):
        now = timezone.now()
        decimal_field = DecimalField(max_digits=20, decimal_places=2)

        return list(
            self.get_revenue_orders(user)
            .filter(
                created_at__year=now.year,
                created_at__month__lte=now.month,
            )
            .annotate(month_num=ExtractMonth("created_at"))
            .values("month_num")
            .annotate(
                revenue=Coalesce(
                    Sum(self.get_line_total_expression()),
                    Value(0, output_field=decimal_field),
                    output_field=decimal_field,
                ),
                orders=Count("id", distinct=True),
                quotes=Count(
                    "id",
                    filter=Q(order_type=Order.OrderType.RFQ),
                    distinct=True,
                ),
            )
            .annotate(
                month=Case(
                    When(month_num=1, then=Value("Jan")),
                    When(month_num=2, then=Value("Feb")),
                    When(month_num=3, then=Value("Mar")),
                    When(month_num=4, then=Value("Apr")),
                    When(month_num=5, then=Value("May")),
                    When(month_num=6, then=Value("Jun")),
                    When(month_num=7, then=Value("Jul")),
                    When(month_num=8, then=Value("Aug")),
                    When(month_num=9, then=Value("Sep")),
                    When(month_num=10, then=Value("Oct")),
                    When(month_num=11, then=Value("Nov")),
                    When(month_num=12, then=Value("Dec")),
                )
            )
            .order_by("month_num")
            .values(
                "month",
                "revenue",
                "orders",
                "quotes",
            )
        )

    def get_sales_by_category(self, user):
        seller_company_ids = self.get_company_ids(user)

        top_categories = (
            Order.objects
            .filter(
                items__product_variant__product__category__isnull=False,
                items__product_variant__product__owner_id__in=seller_company_ids,
            )
            .values("items__product_variant__product__category__name")
            .annotate(orders_count=Count("id", distinct=True))
            .order_by("-orders_count")
            .values_list("items__product_variant__product__category__name", flat=True)[:3]
        )

        return list(
            Order.objects
            .filter(
                items__product_variant__product__category__isnull=False,
                items__product_variant__product__owner_id__in=seller_company_ids,
            )
            .annotate(
                category_name=Case(
                    When(
                        items__product_variant__product__category__name__in=top_categories,
                        then=F("items__product_variant__product__category__name"),
                    ),
                    default=Value("Others"),
                )
            )
            .values("category_name")
            .annotate(orders_count=Count("id", distinct=True))
            .order_by(
                Case(
                    When(category_name="Others", then=Value(1)),
                    default=Value(0),
                ),
                "-orders_count",
            )
        )

    def get_buyer_engagement(self, user):
        since = timezone.now().date() - timezone.timedelta(days=6)

        rows = (
            Conversation.objects.filter(
                seller=user,
                created_at__date__gte=since,
            )
            .annotate(
                weekday=Case(
                    When(created_at__week_day=2, then=Value("Mon")),
                    When(created_at__week_day=3, then=Value("Tue")),
                    When(created_at__week_day=4, then=Value("Wed")),
                    When(created_at__week_day=5, then=Value("Thu")),
                    When(created_at__week_day=6, then=Value("Fri")),
                    When(created_at__week_day=7, then=Value("Sat")),
                    When(created_at__week_day=1, then=Value("Sun")),
                )
            )
            .values("weekday")
            .annotate(chats=Count("id"))
        )

        chats_by_day = {
            row["weekday"]: row["chats"]
            for row in rows
        }

        return [
            {
                "day": day,
                "views": 0,
                "chats": chats_by_day.get(day, 0),
            }
            for day in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        ]

    def get_rfq_pipeline(self, user):
        return self.get_orders(user).filter(
            order_type=Order.OrderType.RFQ
        ).aggregate(
            new=Count(
                "id",
                filter=Q(status=Order.OrderStatus.NEW),
            ),
            pending=Count(
                "id",
                filter=Q(status=Order.OrderStatus.PENDING),
            ),
            negotiation=Count(
                "id",
                filter=Q(status=Order.OrderStatus.NEGOTIATION),
            ),
            accepted=Count(
                "id",
                filter=Q(status=Order.OrderStatus.ACCEPTED),
            ),
            rejected=Count(
                "id",
                filter=Q(status=Order.OrderStatus.REJECTED),
            ),
            closed=Count(
                "id",
                filter=Q(status=Order.OrderStatus.CLOSED),
            ),
        )

    def get_products_with_order_stats(self, user):
        decimal_field = DecimalField(max_digits=20, decimal_places=2)
        integer_field = IntegerField()

        line_total = ExpressionWrapper(
            Coalesce(
                F("product_variants__order_items__price_min"),
                F("product_variants__price_override"),
                F("price_min"),
                Value(0, output_field=decimal_field),
                output_field=decimal_field,
            ) * F("product_variants__order_items__quantity"),
            output_field=decimal_field,
        )

        return (
            Product.objects
            .filter(owner_id__in=self.get_company_ids(user))
            .annotate(
                orders_count=Coalesce(
                    Count(
                        "product_variants__order_items__order",
                        filter=Q(product_variants__order_items__order__isnull=False),
                        distinct=True,
                    ),
                    Value(0),
                    output_field=integer_field,
                ),
                revenue=Coalesce(
                    Sum(
                        line_total,
                        filter=Q(
                            product_variants__order_items__order__status__in=[
                                Order.OrderStatus.ACCEPTED,
                                Order.OrderStatus.CLOSED,
                            ]
                        ),
                    ),
                    Value(0, output_field=decimal_field),
                    output_field=decimal_field,
                ),
                stock=Coalesce(
                    Sum("product_variants__stock_quantity"),
                    Value(0, output_field=integer_field),
                    output_field=integer_field,
                ),
            )
        )


    def get_top_products(self, user):
         return sorted(
            self.get_products_with_order_stats(user),
            key=lambda product: (
                -(product.orders_count or 0),
                -(product.revenue or 0),
                product.name or "",
            ),
        )[:5]


    def get_order_total(self, order):
        price = order.product_variant.price_override

        if price is None:
            price = order.product_variant.product.price_min

        return (price or 0) * order.quantity

    def get_recent_orders(self, user):
        return (
            self.get_orders(user)
            .select_related(
                "buyer",
                "company",
                "conversation",
            )
            .prefetch_related(
                Prefetch(
                    "items",
                    queryset=Order.items.rel.related_model.objects.select_related(
                        "product_variant",
                        "product_variant__product",
                    ),
                )
            )
            .order_by("-created_at")[:5]
        )
