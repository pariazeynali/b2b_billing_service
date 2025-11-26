from rest_framework import serializers
from decimal import Decimal
from ..models import PhoneNumber, Seller, CreditRequest

class BillingSerializer(serializers.Serializer):
    seller_id = serializers.IntegerField() 
    phone_number = serializers.CharField()
    amount = serializers.DecimalField(max_digits=18, decimal_places=2)

    def validate_amount(self, value: Decimal):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive")
        return value
    

class SellerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seller
        fields = ['id', 'name', 'balance']

class PhoneNumberSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhoneNumber
        fields = ['id', 'number', 'credit']


class CreditRequestSerializer(serializers.ModelSerializer):
    seller = SellerSerializer(read_only=True)

    class Meta:
        model = CreditRequest
        fields = [
            'id',
            'seller',
            'amount',
            'status',
            'applied',
            'created_at',
            'processed_at',
        ]


class CreditRequestCreateSerializer(serializers.ModelSerializer):
    seller_id = serializers.IntegerField(write_only=True)
    class Meta:
        model = CreditRequest
        fields = ['seller_id', 'amount']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive")
        return value
