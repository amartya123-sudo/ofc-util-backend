from django.db.models import Sum
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Sale, SaleItem
from .serializers import SaleSerializer
from firm.models import Firm
from datetime import time
from django.utils import timezone
from authentication.middleware import JWTAuthentication

class SaleListCreateView(APIView):
    def get(self, request):
        firm = JWTAuthentication.authenticate(request)
        search = request.query_params.get("search")
        today = request.query_params.get("today")

        sales = Sale.objects.filter(firm=firm).prefetch_related("items", "items__item").order_by("-sale_date")

        if today == "true":
            today_date = timezone.now().date()
            sales = sales.filter(
                sale_date=today_date
            )
        if search:
            sales = sales.filter(
                items__item__item_name__icontains=search
            ).distinct()
        serializer = SaleSerializer(
            sales,
            many=True
        )

        sale_items = SaleItem.objects.filter(
            sale__in=sales
        )
        total_amount = (
            sale_items.aggregate(
                total=Sum("amount")
            )["total"]
            or 0
        )
        total_qty = (
            sale_items.aggregate(
                total=Sum("qty")
            )["total"]
            or 0
        )
        
        return Response({
            "sales": serializer.data,
            "summary": {
                "total_amount": total_amount,
                "total_qty": total_qty,
                "total_entries": sales.count()
            }
        })

    def post(self, request):
        try:
            firm = JWTAuthentication.authenticate(
                request
            )
            sale_date = request.data.get(
                "sale_date"
            )
            items_data = request.data.get(
                "items",
                []
            )
            if Sale.objects.filter(
                firm=firm,
                sale_date=sale_date
            ).exists():
                return Response(
                    {
                        "success": False,
                        "message":
                        "Sale already exists for this date"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            sale = Sale.objects.create(
                firm=firm,
                sale_date=sale_date
            )
            for row in items_data:
                SaleItem.objects.create(
                    sale=sale,
                    item_id=row["item"],
                    qty=row["qty"],
                    rate=row["rate"],
                    amount=row["amount"]
                )

            serializer = SaleSerializer(
                sale
            )

            return Response({

                "success": True,

                "sale": serializer.data

            })

        except Exception as e:

            return Response(

                {
                    "success": False,
                    "message": str(e)
                },

                status=status.HTTP_400_BAD_REQUEST

            )

class SaleEditRequestView(APIView):

    def post(self, request, id):

        firm = JWTAuthentication.authenticate(request)

        sale = Sale.objects.get(
            id=id,
            firm=firm
        )

        if sale.edit_request_pending:

            return Response(
                {
                    "success": False,
                    "message": "Request already pending."
                },
                status=400
            )

        sale.edit_request_pending = True
        sale.save()

        return Response(
            {
                "success": True,
                "message": "Edit request submitted."
            }
        )
    
class SaleUpdateView(APIView):

    def put(self, request, id):

        firm = JWTAuthentication.authenticate(request)

        sale = Sale.objects.get(
            id=id,
            firm=firm
        )

        allowed = (
            timezone.localtime(sale.created_at).date() == timezone.localtime().date()
            or sale.can_edit
        )

        if not allowed:

            return Response(
                {
                    "success": False,
                    "message": "Editing not allowed."
                },
                status=403
            )

        sale.items.all().delete()

        for row in request.data["items"]:

            SaleItem.objects.create(
                sale=sale,
                item_id=row["item"],
                qty=row["qty"],
                rate=row["rate"],
                amount=row["amount"]
            )

        if sale.can_edit:

            sale.can_edit = False
            sale.edit_request_pending = False
            sale.save()

        return Response(
            {
                "success": True,
                "message": "Sale updated successfully."
            }
        )
class RequestSaleEditView(APIView):

    def post(self, request, id):
        sale = Sale.objects.get(id=id)

        if sale.edit_request_pending:
            return Response(
                {"message": "Request already pending"},
                status=400
            )

        sale.edit_request_pending = True
        sale.save()

        return Response({
            "success": True,
            "message": "Edit request sent"
        })