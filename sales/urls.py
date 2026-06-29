from django.urls import path
from .views import RequestSaleEditView, SaleEditRequestView, SaleListCreateView, SaleUpdateView

urlpatterns = [
    path(
        "",
        SaleListCreateView.as_view()
    ),

    path(
        "<int:id>/",
        SaleUpdateView.as_view()
    ),

    path(
        "<int:id>/request-edit/",
        SaleEditRequestView.as_view()
    ),
]