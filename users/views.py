from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer, UserSerializer
from .models import User
from .permissions import IsAdmin

# Register - faqat yangi Guest yaratadi
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

# Hozirgi user haqida info
class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

# Statistika - faqat Admin ko‘radi
class StatsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        data = {
            "total_users": User.objects.count(),
            "admins": User.objects.filter(role="admin").count(),
            "staffs": User.objects.filter(role="staff").count(),
            "guests": User.objects.filter(role="guest").count(),
        }
        return Response(data)
