from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import (
    RoomViewSet, ServiceViewSet, ReservationViewSet,
    PaymentViewSet, StatsView, DashboardStatsView
)
from .api_recommend import RecommendationView

router = DefaultRouter()
router.register('rooms', RoomViewSet, basename='rooms')
router.register('services', ServiceViewSet, basename='services')
router.register('reservations', ReservationViewSet, basename='reservations')
router.register('payments', PaymentViewSet, basename='payments')

urlpatterns = [
    path('', include(router.urls)),
    path('stats/', StatsView.as_view(), name='stats'),
    path('dashboard-stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('recommend/', RecommendationView.as_view(), name='recommend'),
]

