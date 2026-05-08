from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import Coalesce, TruncMonth
from django.utils import timezone

from apps.authentication.models import User
from apps.order.models import Order


class AdminRepository:
    def get_today_orders_count(self):
        today = timezone.now().date()
        return Order.objects.filter(
            created_at__date=today,
            order_type=Order.OrderType.READY,
        ).count()

    def get_today_rfq_orders_count(self):
        today = timezone.now().date()
        return Order.objects.filter(
            created_at__date=today,
            order_type=Order.OrderType.RFQ,
        ).count()

    def get_last_30_days_stats(self):
        since = timezone.now().date() - timezone.timedelta(days=30)

        total_spent = (
            Order.objects.filter(created_at__date__gte=since)
            .annotate(
                line_total=ExpressionWrapper(
                    Coalesce(F("product_variant__price_override"), 0) * F("quantity"),
                    output_field=DecimalField(max_digits=20, decimal_places=2),
                )
            )
            .aggregate(total=Sum("line_total"))["total"]
            or 0
        )

        orders_count = Order.objects.filter(created_at__date__gte=since).count()

        verified_sellers_count = User.objects.filter(
            created_at__date__gte=since,
            role=User.Roles.SELLER,
            is_verified=True,
        ).count()

        total_users_count = User.objects.filter(
            created_at__date__gte=since,
        ).count()

        return {
            "total_spent": total_spent,
            "orders_count": orders_count,
            "verified_sellers_count": verified_sellers_count,
            "total_users_count": total_users_count,
        }

    def get_user_counts(self):
        sellers = User.objects.filter(role=User.Roles.SELLER).count()
        buyers = User.objects.filter(role=User.Roles.BUYER).count()
        return {"sellers": sellers, "buyers": buyers, "total_users": sellers + buyers}

    def get_monthly_revenue_stats(self):
        now = timezone.now()
        year = now.year
        current_month = now.month

        rows = (
            Order.objects.filter(
                created_at__year=year,
                created_at__month__lte=current_month,
            )
            .annotate(
                month=TruncMonth("created_at"),
                line_total=ExpressionWrapper(
                    Coalesce(F("product_variant__price_override"), 0) * F("quantity"),
                    output_field=DecimalField(max_digits=20, decimal_places=2),
                ),
            )
            .values("month")
            .annotate(total=Sum("line_total"))
            .order_by("month")
        )

        month_names = [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ]
        totals_by_month = {row["month"].month: row["total"] for row in rows}

        return [
            {"month": month_names[m - 1], "total": totals_by_month.get(m, 0)}
            for m in range(1, current_month + 1)
        ]
