from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Reservation

@receiver(post_save, sender=Reservation)
def update_room_availability_on_save(sender, instance, created, **kwargs):
    room = instance.room
    if instance.status in ['confirmed','checked_in']:
        room.is_available = False
    elif instance.status in ['checked_out','cancelled']:
        room.is_available = True
    room.save()

@receiver(post_delete, sender=Reservation)
def update_room_on_delete(sender, instance, **kwargs):
    room = instance.room
    room.is_available = True
    room.save()
