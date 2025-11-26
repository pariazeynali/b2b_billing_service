from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions,generics
from ..models import Seller, PhoneNumber, CreditRequest
from .serializers import BillingSerializer, SellerSerializer, CreditRequestSerializer, CreditRequestCreateSerializer, PhoneNumberSerializer
from ..services import perform_billing, apply_credit_request
from drf_yasg.utils import swagger_auto_schema

class SellerListView(generics.ListAPIView):
    queryset = Seller.objects.all()
    serializer_class = SellerSerializer
    permission_classes = [permissions.AllowAny] 

class SellerDetailView(generics.RetrieveAPIView):
    queryset = Seller.objects.all()
    serializer_class = SellerSerializer
    permission_classes = [permissions.AllowAny]

class PhoneNumberView(generics.ListAPIView):
    queryset = PhoneNumber.objects.all()
    serializer_class = PhoneNumberSerializer
    permission_classes = [permissions.AllowAny] 

class CreditRequestListView(generics.ListAPIView):
    serializer_class = CreditRequestSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = CreditRequest.objects.select_related('seller').all()
        seller_id = self.request.query_params.get('seller_id')
        if seller_id:
            qs = qs.filter(seller_id=seller_id)
        return qs

class CreditRequestCreateView(generics.CreateAPIView):
    serializer_class = CreditRequestCreateSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        seller_id = serializer.validated_data['seller_id']
        if not seller_id:
            raise ValueError("X-Seller-Id header is required")

        seller = Seller.objects.get(id=seller_id)

        serializer.save(
            seller=seller,
            status=CreditRequest.STATUS_PENDING,
        )


class CreditRequestApproveView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        """
        Approve and apply a credit request atomically.
        """
        try:
            cr = CreditRequest.objects.get(pk=pk)
        except CreditRequest.DoesNotExist:
            return Response(
                {"detail": "CreditRequest not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if cr.status == CreditRequest.STATUS_APPROVED and cr.applied:
            serializer = CreditRequestSerializer(cr)
            return Response(serializer.data, status=status.HTTP_200_OK)

        cr.status = CreditRequest.STATUS_APPROVED
        cr.save(update_fields=['status'])

        cr = apply_credit_request(cr.id)

        serializer = CreditRequestSerializer(cr)
        return Response(serializer.data, status=status.HTTP_200_OK)



class BillingView(APIView):

    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(
        request_body=BillingSerializer,
        responses={201: "Credit inserted successfully", 400: "Validation error"},
        operation_description="Charge a phone using seller balance."
    )
    def post(self, request, *args, **kwargs):
        serializer = BillingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone_str = serializer.validated_data['phone_number']
        amount = serializer.validated_data['amount']
        seller_id = serializer.validated_data['seller_id']

        seller = Seller.objects.get(id=seller_id)

        phone, _ = PhoneNumber.objects.get_or_create(number=phone_str)

        billing = perform_billing(
            seller=seller,
            phone_number=phone,
            amount=amount
        )

        return Response(
            {
                "billing_id": billing.id,
                "seller_id": billing.seller_id,
                "phone_number": billing.phone_number.number,
                "amount": str(billing.amount),
            },
            status=status.HTTP_201_CREATED,
        )
