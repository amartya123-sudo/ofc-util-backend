from django.urls import path

from .views import (
    AdminLoginView,
    FirmListCreateView,
    FirmDetailView,
    ItemListCreateView,
    GSTMonthlyReportView,
    EditRequestListView,
    ApproveEditRequestView,
    RejectSaleEditRequestView,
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

    path(
        "firms/<int:id>/gst-report/",
        GSTMonthlyReportView.as_view(),
    ),

    path(
        "edit-requests/",
        EditRequestListView.as_view()
    ),

    path(
        "edit-requests/<int:id>/approve/",
        ApproveEditRequestView.as_view()
    ),
    path(
        "edit-requests/<int:id>/reject/",
        RejectSaleEditRequestView.as_view(),
    ),
    
]