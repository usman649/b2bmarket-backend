from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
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

    def get_current_week_joined_users(self):
        today = timezone.now().date()
        week_start = today - timezone.timedelta(days=today.weekday())  # Monday

        rows = (
            User.objects.filter(
                created_at__date__gte=week_start, created_at__date__lte=today
            )
            .values("created_at__date")
            .annotate(count=Count("id"))
        )
        counts_by_date = {row["created_at__date"]: row["count"] for row in rows}

        day_names = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        ]
        return [
            {
                "day": day_names[(week_start + timezone.timedelta(days=i)).weekday()],
                "count": counts_by_date.get(week_start + timezone.timedelta(days=i), 0),
            }
            for i in range((today - week_start).days + 1)
        ]

    def get_rfq_orders_count_by_status(self):
        rows = (
            Order.objects.filter(order_type=Order.OrderType.RFQ)
            .values("status")
            .annotate(count=Count("id"))
        )
        counts = {row["status"]: row["count"] for row in rows}
        return {
            status: counts.get(status, 0) for status, _ in Order.OrderStatus.choices
        }

    def get_orders_count_by_category(self):
        rows = list(
            Order.objects.filter(product_variant__product__category__isnull=False)
            .values(category_name=F("product_variant__product__category__name"))
            .annotate(orders_count=Count("id"))
            .order_by("-orders_count")
        )
        result = rows[:3]
        others_count = sum(row["orders_count"] for row in rows[3:])
        if others_count > 0:
            result = list(result) + [
                {"category_name": "Others", "orders_count": others_count}
            ]
        return result

    def get_top_companies_by_orders(self):
        return list(
            Order.objects.values(
                company_name=F("product_variant__product__owner__name"),
            )
            .annotate(
                orders_count=Count("id"),
                orders_total=Sum(
                    ExpressionWrapper(
                        Coalesce(F("product_variant__price_override"), 0)
                        * F("quantity"),
                        output_field=DecimalField(max_digits=20, decimal_places=2),
                    )
                ),
            )
            .order_by("-orders_count")[:5]
        )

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
