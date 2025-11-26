from django.urls import path
from .api.views import BillingView, SellerListView, SellerDetailView, CreditRequestListView, CreditRequestCreateView, CreditRequestApproveView, PhoneNumberView

urlpatterns = [
    path('sellers/', SellerListView.as_view(), name='seller-list'),
    path('sellers/<int:pk>/', SellerDetailView.as_view(), name='seller-detail'),

    path('phone-numbers/', PhoneNumberView.as_view(), name='phone-number-list'),

    path('credit-requests/', CreditRequestListView.as_view(), name='credit-request-list'),
    path('credit-requests/create/', CreditRequestCreateView.as_view(), name='credit-request-create'),
    path('credit-requests/<int:pk>/approve/', CreditRequestApproveView.as_view(), name='credit-request-approve'),

    path('billing/', BillingView.as_view(), name='billing'),
]
