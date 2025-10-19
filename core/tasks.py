from celery import shared_task
from django.db import models

from django.core.mail import send_mail
from .models import Reservation
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import os

@shared_task
def send_reservation_confirmed_notification(reservation_id):
    try:
        res = Reservation.objects.get(pk=reservation_id)
    except Reservation.DoesNotExist:
        return
    subject = f'Reservation Confirmed #{res.id}'
    message = f'Hello {res.guest.username}, your reservation for room {res.room} from {res.check_in} to {res.check_out} is confirmed.'
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [res.guest.email or ''])
    # SMS (uses Twilio if configured)
    send_sms(res.guest, message)
    return True

def send_sms(user, message):
    # If Twilio credentials are present, attempt to send SMS. Otherwise print placeholder.
    sid = settings.TWILIO_ACCOUNT_SID
    token = settings.TWILIO_AUTH_TOKEN
    from_number = settings.TWILIO_FROM_NUMBER
    to_number = getattr(user, 'phone_number', '') or ''
    if sid and token and from_number and to_number:
        try:
            from twilio.rest import Client
            client = Client(sid, token)
            client.messages.create(body=message, from_=from_number, to=to_number)
            print(f'[SMS SENT] to {to_number}')
        except Exception as e:
            print('[SMS ERROR]', e)
    else:
        # placeholder
        print(f'[SMS placeholder] To={getattr(user, "username", "")} Message={message}')

@shared_task
def recommend_for_user(user_id, limit=5):
    from users.models import User
    from .models import Room
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return []
    rooms = Room.objects.filter(reservations__guest=user).distinct()[:limit]
    if rooms.exists():
        return [r.id for r in rooms]
    popular = Room.objects.annotate(cnt=models.Count('reservations')).order_by('-cnt')[:limit]
    return [r.id for r in popular]

@shared_task
def enqueue_upcoming_reservation_reminders():
    """Find reservations starting within next 24-25 hours and in status 'confirmed' and enqueue reminders."""
    now = timezone.now().date()
    window_start = now + timedelta(days=1)  # approx 24h from now (date-level)
    window_end = now + timedelta(days=2)
    qs = Reservation.objects.filter(check_in__gte=window_start, check_in__lt=window_end, status__in=['confirmed','new'])
    for res in qs:
        send_upcoming_reservation_reminder.delay(res.id)
    return qs.count()

@shared_task
def send_upcoming_reservation_reminder(reservation_id):
    try:
        res = Reservation.objects.get(pk=reservation_id)
    except Reservation.DoesNotExist:
        return
    subject = f'Reservation Reminder #{res.id}'
    message = f'Reminder: your reservation for room {res.room} starts on {res.check_in}. We look forward to seeing you!'
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [res.guest.email or ''])
    send_sms(res.guest, message)
    return True
