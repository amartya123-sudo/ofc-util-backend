from rest_framework import serializers
from firm.models import Firm
from sales.models import Item


class FirmSerializer(serializers.ModelSerializer):

    class Meta:
        model = Firm
        fields = "__all__"

class ItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = Item
        fields = "__all__"