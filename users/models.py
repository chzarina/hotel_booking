from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("staff", "Staff"),
        ("guest", "Guest"),
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="guest")

    def is_admin(self):
        return self.role == "admin"

    def is_staff_role(self):
        return self.role == "staff"

    def is_guest(self):
        return self.role == "guest"

