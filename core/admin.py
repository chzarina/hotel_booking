from django.contrib import admin
from .models import Room, Service, Reservation, ReservationService, Payment

admin.site.register(Room)
admin.site.register(Service)
admin.site.register(Reservation)
admin.site.register(ReservationService)
admin.site.register(Payment)
