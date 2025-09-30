from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import RoomViewSet, ServiceViewSet, ReservationViewSet, PaymentViewSet, StatsView

router = DefaultRouter()
router.register('rooms', RoomViewSet, basename='rooms')
router.register('services', ServiceViewSet, basename='services')
router.register('reservations', ReservationViewSet, basename='reservations')
router.register('payments', PaymentViewSet, basename='payments')

urlpatterns = [
    path('', include(router.urls)),
    path('stats/', StatsView.as_view(), name='stats'),
]

from .api_recommend import RecommendationView
from django.urls import path

urlpatterns += [
    path('recommend/', RecommendationView.as_view(), name='recommend'),
]
