from django.urls import path

from .views import (
    AdminLoginView,
    FirmListCreateView,
    FirmDetailView,
    ItemListCreateView,
    GSTMonthlyReportView,
)

urlpatterns = [

    path(
        "login/",
        AdminLoginView.as_view()
    ),

    path(
        "firms/",
        FirmListCreateView.as_view()
    ),

    path(
        "firms/<int:id>/",
        FirmDetailView.as_view()
    ),

    path(
        "items/",
        ItemListCreateView.as_view()
    ),
    # admin_panel/urls.py

    path(
        "firms/<int:id>/gst-report/",
        GSTMonthlyReportView.as_view(),
    )
    
]