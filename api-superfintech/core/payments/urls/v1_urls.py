from django.urls import path
from ..views.payment_create_view import PaymentCreateView

urlpatterns = [
    path('payments/', PaymentCreateView.as_view(), name='payment-create'),
]

