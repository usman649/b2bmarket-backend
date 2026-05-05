from django.urls import path

from apps.core.api.v1.views.aboutus import AboutUsView, AboutUsDetailView, AboutUsImageView
from apps.core.api.v1.views.contacts import ContactView
from apps.core.api.v1.views.faqs import FaqCreateListView, FaqDetailUpdateDeleteView

urlpatterns = [
    path("contact/", ContactView.as_view(), name="contact"),
    path("faq/", FaqCreateListView.as_view(), name="faq"),
    path("faq/<int:id>/", FaqDetailUpdateDeleteView.as_view(), name="faq-detail"),
    path("about/", AboutUsView.as_view(), name="about"),
    path("about-us/", AboutUsDetailView.as_view(), name="about"),
    path("about-us/image/", AboutUsImageView.as_view(), name="about-image"),
]
