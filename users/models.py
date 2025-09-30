from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin','Admin'),
        ('staff','Staff'),
        ('guest','Guest'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='guest')
    phone_number = models.CharField(max_length=50, blank=True, null=True)

    def is_admin(self):
        return self.role == 'admin' or self.is_superuser

    def is_staff_role(self):
        return self.role == 'staff'
