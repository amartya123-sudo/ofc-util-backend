from rest_framework import serializers
from .models import Sale, SaleItem, Item
from django.utils import timezone
from datetime import time

class SaleItemSerializer(serializers.ModelSerializer):

    item_name = serializers.CharField(
        source="item.item_name",
        read_only=True
    )

    hsn_code = serializers.CharField(
        source="item.hsn_code",
        read_only=True
    )

    gst_rate = serializers.DecimalField(
        source="item.gst_rate",
        max_digits=5,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = SaleItem
        fields = [
            "id",
            "item",
            "item_name",
            "hsn_code",
            "gst_rate",
            "qty",
            "rate",
            "amount",
            "taxable_amount",
            "cgst_amount",
            "sgst_amount"
        ]


class SaleSerializer(serializers.ModelSerializer):
    can_edit = serializers.SerializerMethodField()

    items = SaleItemSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Sale
        fields = [
            "id",
            "sale_date",
            "can_edit",
            "edit_request_pending",
            "items"
        ]
    def get_can_edit(self, obj):
        now = timezone.localtime()

        if obj.can_edit:
            return True

        return timezone.localtime(obj.created_at).date() == now.date()