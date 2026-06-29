from django.contrib.auth import authenticate
from django.db.models import Sum
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from sales.models import Sale, SaleItem
from sales.serializers import SaleSerializer

from firm.models import Firm
from .serializers import FirmSerializer, ItemSerializer
from .utils import generate_firm_code
from sales.models import Item


class AdminLoginView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(
            username=username,
            password=password
        )

        if not user:
            return Response(
                {
                    "success": False,
                    "message": "Invalid username or password"
                },
                status=401 
            )

        refresh = RefreshToken.for_user(user)

        return Response({
            "success": True,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "username": user.username
        })
    
class FirmListCreateView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        firms = Firm.objects.all().order_by("firm_name")

        serializer = FirmSerializer(
            firms,
            many=True
        )

        return Response(serializer.data)

    def post(self, request):

        firm_name = request.data.get(
            "firm_name"
        )

        gst_number = request.data.get(
            "gst_number"
        )

        address = request.data.get(
            "address"
        )

        firm_code = generate_firm_code(
            gst_number
        )

        firm = Firm.objects.create(
            firm_name=firm_name,
            gst_number=gst_number,
            address=address,
            firm_code=firm_code
        )

        serializer = FirmSerializer(
            firm
        )

        return Response(serializer.data)

# class FirmDetailView(APIView):

#     authentication_classes = [JWTAuthentication]
#     permission_classes = [IsAuthenticated]

#     def get(self, request, id):

#         firm = Firm.objects.get(id=id)

#         sales = Sale.objects.filter(
#             firm=firm
#         ).prefetch_related(
#             "items",
#             "items__item"
#         ).order_by(
#             "-sale_date"
#         )

#         firm_serializer = FirmSerializer(firm)

#         sales_serializer = SaleSerializer(
#             sales,
#             many=True
#         )

#         total_amount = 0
#         total_sales = 0

#         for sale in sales:
#             for item in sale.items.all():
#                 total_amount += item.amount
#                 total_sales += 1

#         return Response({
#             "firm": firm_serializer.data,
#             "sales": sales_serializer.data,
#             "total_sales": total_sales,
#             "total_amount": total_amount
#         })
class FirmDetailView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, id):

        firm = Firm.objects.get(id=id)

        sales = Sale.objects.filter(
            firm=firm
        ).prefetch_related(
            "items",
            "items__item"
        ).order_by(
            "-sale_date"
        )

        firm_serializer = FirmSerializer(firm)

        sales_serializer = SaleSerializer(
            sales,
            many=True
        )

        total_amount = 0
        total_sales = 0

        for sale in sales:
            for item in sale.items.all():
                total_amount += item.amount
                total_sales += 1

        return Response({
            "firm": firm_serializer.data,
            "sales": sales_serializer.data,
            "total_sales": total_sales,
            "total_amount": total_amount
        })

    def put(self, request, id):

        try:
            firm = Firm.objects.get(id=id)

            firm.firm_name = request.data.get(
                "firm_name",
                firm.firm_name
            )

            firm.gst_number = request.data.get(
                "gst_number",
                firm.gst_number
            )

            firm.address = request.data.get(
                "address",
                firm.address
            )

            # Update firm code if GST changes
            firm.firm_code = generate_firm_code(
                firm.gst_number
            )

            firm.save()

            serializer = FirmSerializer(firm)

            return Response({
                "success": True,
                "firm": serializer.data
            })

        except Firm.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Firm not found"
                },
                status=404
            )

    def delete(self, request, id):

        try:
            firm = Firm.objects.get(id=id)

            firm.delete()

            return Response({
                "success": True,
                "message": "Firm deleted successfully"
            })

        except Firm.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Firm not found"
                },
                status=404
            )
class ItemListCreateView(APIView):

    def get(self, request):

        items = Item.objects.all().order_by(
            "item_name"
        )

        serializer = ItemSerializer(
            items,
            many=True
        )

        return Response(serializer.data)

    def post(self, request):

        authentication_classes = [JWTAuthentication]
        permission_classes = [IsAuthenticated]

        item_name = request.data.get("item_name")
        hsn_code = request.data.get("hsn_code")
        gst_rate = request.data.get("gst_rate")

        item = Item.objects.create(
            item_name=item_name,
            hsn_code=hsn_code,
            gst_rate=gst_rate
        )

        serializer = ItemSerializer(
            item
        )

        return Response(
            serializer.data
        )

class GSTMonthlyReportView(APIView):

    def get(self, request, id):

        month = int(request.GET.get("month"))
        year = int(request.GET.get("year"))

        firm = Firm.objects.get(id=id)

        sale_items = SaleItem.objects.filter(
            sale__firm=firm,
            sale__sale_date__month=month,
            sale__sale_date__year=year
        ).select_related("item")

        total_taxable = (
            sale_items.aggregate(
                total=Sum("taxable_amount")
            )["total"] or 0
        )

        total_cgst = (
            sale_items.aggregate(
                total=Sum("cgst_amount")
            )["total"] or 0
        )

        total_sgst = (
            sale_items.aggregate(
                total=Sum("sgst_amount")
            )["total"] or 0
        )

        hsn_rows = []

        grouped = {}

        for row in sale_items:

            hsn = row.item.hsn_code

            if hsn not in grouped:
                grouped[hsn] = {
                    "qty": 0,
                    "val": 0,
                    "txval": 0,
                    "camt": 0,
                    "samt": 0
                }

            grouped[hsn]["qty"] += float(row.qty)
            grouped[hsn]["val"] += float(row.amount)
            grouped[hsn]["txval"] += float(row.taxable_amount)
            grouped[hsn]["camt"] += float(row.cgst_amount)
            grouped[hsn]["samt"] += float(row.sgst_amount)

        counter = 1

        for hsn, values in grouped.items():

            hsn_rows.append({
                "num": counter,
                "hsn_sc": hsn,
                "uqc": "LTR",
                "qty": values["qty"],
                "val": values["val"],
                "txval": values["txval"],
                "iamt": 0,
                "camt": values["camt"],
                "samt": values["samt"],
                "csamt": 0
            })

            counter += 1

        sales = Sale.objects.filter(
            firm=firm,
            sale_date__month=month,
            sale_date__year=year
        ).order_by("id")
        taxable_items = sale_items.filter(
            item__gst_rate__gt=0
        )
        has_taxable_items = taxable_items.exists()

        nil_amount = (
            sale_items.filter(item__gst_rate=0)
            .aggregate(total=Sum("amount"))["total"]
            or 0
        )

        result = {
                "gstin": firm.gst_number,
                "fp": f"{month:02d}{year}",
                "gt": 0,
                "cur_gt": 0,
            }

        if has_taxable_items:
            result["b2cs"] = [
                {
                    "rt": 18,
                    "sply_ty": "INTRA",
                    "pos": firm.gst_number[:2],
                    "typ": "OE",
                    "txval": float(total_taxable),
                    "camt": float(total_cgst),
                    "samt": float(total_sgst),
                    "csamt": 0
                }
            ]

        result["nil"] = {
            "inv": [
                {
                    "sply_ty": "INTRAB2C",
                    "expt_amt": 0,
                    "nil_amt": float(nil_amount),
                    "ngsup_amt": 0
                }
            ]
        }

        result["hsn"] = {
            "data": hsn_rows
        }

        result["doc_issue"] = {
            "doc_det": [
                {
                    "doc_num": 1,
                    "doc_typ": "Invoices for outward supply",
                    "docs": [
                        {
                            "num": 1,
                            "from": str(sales.first().id) if sales.exists() else "0",
                            "to": str(sales.last().id) if sales.exists() else "0",
                            "totnum": sales.count(),
                            "cancel": 0,
                            "net_issue": sales.count()
                        }
                    ]
                }
            ]
        }
        return Response(result)
    
class EditRequestListView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        sales = Sale.objects.filter(
            edit_request_pending=True
        ).select_related("firm")

        data = []

        for sale in sales:

            data.append({

                "id": sale.id,

                "firm_id": sale.firm.id,

                "firm_name": sale.firm.firm_name,

                "sale_date": sale.sale_date

            })

        return Response(data)
    
class ApproveEditRequestView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, id):

        sale = Sale.objects.get(id=id)
        sale.can_edit = True
        sale.edit_request_pending = False
        sale.save()
        return Response({
            "success": True,
            "message": "Request approved."
        })
    
class RejectSaleEditRequestView(APIView):

    def post(self, request, id):
        sale = Sale.objects.get(id=id)
        sale.edit_request_pending = False
        sale.can_edit = False
        sale.save()

        return Response({
            "success": True,
            "message": "Request rejected."
        })