from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Count, Sum
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

from .models import Room, Service, Reservation, Payment
from .serializers import (
    RoomSerializer, ServiceSerializer,
    ReservationSerializer, CreateReservationSerializer,
    PaymentSerializer
)
from .permissions import IsAdminOrReadOnly, IsOwnerOrStaff
from users.permissions import IsStaffOrAdmin
from users.models import User  # ✅ kerak bo‘ladi

# ------------------ ROOMS ------------------
class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['number', 'name', 'type', 'amenities']

    @method_decorator(cache_page(60 * 2))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


# ------------------ SERVICES ------------------
class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    permission_classes = [IsAdminOrReadOnly]


# ------------------ RESERVATIONS ------------------
class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.select_related('room', 'guest').all()
    permission_classes = [IsAuthenticated, IsOwnerOrStaff]

    def get_serializer_class(self):
        if self.action in ['create']:
            return CreateReservationSerializer
        return ReservationSerializer

    def perform_create(self, serializer):
        # Guestni request.user sifatida avtomatik saqlaymiz
        serializer.save(guest=self.request.user)

        # Booking narxini hisoblash
        res = serializer.instance
        nights = (res.check_out - res.check_in).days
        res.total_amount = res.room.price * nights
        res.save()

    @action(detail=True, methods=['post'], permission_classes=[IsStaffOrAdmin])
    def confirm(self, request, pk=None):
        res = self.get_object()
        res.status = 'confirmed'
        res.save()

        # ✅ Celery orqali bildirishnoma yuborish
        from .tasks import send_reservation_confirmed_notification
        send_reservation_confirmed_notification.delay(res.id)

        return Response({'status': 'confirmed'})

    @action(detail=True, methods=['post'], permission_classes=[IsOwnerOrStaff])
    def cancel(self, request, pk=None):
        res = self.get_object()
        res.status = 'cancelled'
        res.save()
        return Response({'status': 'cancelled'})


# ------------------ PAYMENTS ------------------
class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save()
        res = serializer.instance.reservation
        paid = res.payments.aggregate(total=Sum('amount'))['total'] or 0
        # (Qo‘shimcha: to‘lovdan so‘ng statusni yangilash bo‘lishi mumkin)


# ------------------ REPORTS / STATS ------------------
class StatsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        # Eng ko‘p band qilingan xonalar
        popular_rooms = Room.objects.annotate(
            cnt=Count('reservations')
        ).order_by('-cnt')[:5].values('number', 'name', 'cnt')

        # Eng faol foydalanuvchilar
        top_guests = User.objects.annotate(
            cnt=Count('reservations')
        ).order_by('-cnt')[:5].values('username', 'cnt')

        # Umumiy to‘lov summasi
        total_income = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0

        # Bugungi kun bandlik darajasi (%)
        today = timezone.now().date()
        total_rooms = Room.objects.count() or 1
        occupied = Reservation.objects.filter(
            check_in__lte=today,
            check_out__gt=today,
            status__in=['confirmed', 'checked_in']
        ).count()
        occupancy = round((occupied / total_rooms) * 100, 2)

        return Response({
            'popular_rooms': list(popular_rooms),
            'top_guests': list(top_guests),
            'total_income': total_income,
            'occupancy_today_percent': occupancy,
        })


# ------------------ DASHBOARD STATS (Frontend uchun soddalashgan) ------------------
class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated, IsStaffOrAdmin]

    def get(self, request):
        total_bookings = Reservation.objects.count()
        total_rooms = Room.objects.count()
        total_users = User.objects.count()

        today = timezone.now().date()
        total_rooms_count = Room.objects.count() or 1
        occupied_today = Reservation.objects.filter(
            check_in__lte=today,
            check_out__gt=today,
            status__in=['confirmed', 'checked_in']
        ).count()
        occupancy_rate = round((occupied_today / total_rooms_count) * 100, 2)

        return Response({
            'total_bookings': total_bookings,
            'total_rooms': total_rooms,
            'total_users': total_users,
            'occupancy_rate': occupancy_rate,
        })
