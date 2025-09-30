from django.db import models
from django.conf import settings

class Room(models.Model):
    ROOM_TYPES = (('single','Single'),('double','Double'),('suite','Suite'))
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20, unique=True)
    type = models.CharField(max_length=10, choices=ROOM_TYPES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)
    amenities = models.JSONField(default=list, blank=True)  # e.g. ["Wi-Fi","TV","Minibar"]

    def __str__(self):
        return f'{self.number} - {self.name}'

class Service(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return self.name

class Reservation(models.Model):
    STATUS_CHOICES = (
        ('new','New'),
        ('confirmed','Confirmed'),
        ('checked_in','Checked In'),
        ('checked_out','Checked Out'),
        ('cancelled','Cancelled'),
    )
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reservations')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name='reservations')
    check_in = models.DateField()
    check_out = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    services = models.ManyToManyField(Service, through='ReservationService', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ReservationService(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

class Payment(models.Model):
    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)
    method = models.CharField(max_length=50, default='online')  # or 'cash'
    transaction_id = models.CharField(max_length=200, blank=True, null=True)
