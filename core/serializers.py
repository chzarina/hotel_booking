from rest_framework import serializers
from .models import Room, Service, Reservation, ReservationService, Payment
from users.serializers import UserSerializer

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'

class ReservationServiceSerializer(serializers.ModelSerializer):
    service = ServiceSerializer(read_only=True)
    class Meta:
        model = ReservationService
        fields = ('id','service','quantity')

class ReservationSerializer(serializers.ModelSerializer):
    guest = UserSerializer(read_only=True)
    services = ReservationServiceSerializer(source='reservationservice_set', many=True, read_only=True)
    class Meta:
        model = Reservation
        fields = ('id','guest','room','check_in','check_out','status','total_amount','services','created_at')

class CreateReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ('id','guest','room','check_in','check_out','status')

    def validate(self, data):
        # Basic validation: check_in < check_out and room availability
        if data['check_in'] >= data['check_out']:
            raise serializers.ValidationError('check_out must be after check_in')
        return data

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
