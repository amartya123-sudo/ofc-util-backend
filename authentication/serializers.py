from rest_framework import serializers


class LoginSerializer(serializers.Serializer):
    firm_code = serializers.CharField(max_length=20)