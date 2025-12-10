from django.urls import path, include
from rest_framework.routers import DefaultRouter
from ..views.payment_viewset import PaymentViewSet
from ..views.payment_create_view import PaymentCreateView

router = DefaultRouter()
router.register(r'payments', PaymentViewSet, basename='payment')

urlpatterns = [
    path('payments/', PaymentCreateView.as_view(), name='payment-create'),
    path('', include(router.urls)),
]

