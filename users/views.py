from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from .serializers import RegisterSerializer, UserSerializer
from .models import User
from .permissions import IsAdmin



# ✅ Ro‘yxatdan o‘tish (Guest user sifatida)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


# ✅ Login (JWT token qaytaradi)
@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        # Foydalanuvchini tekshirish
        user = authenticate(username=username, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role
                }
            }, status=status.HTTP_200_OK)

        # Login xato bo‘lsa
        return Response(
            {"detail": "Invalid username or password"},
            status=status.HTTP_403_FORBIDDEN
        )



class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def patch(self, request, *args, **kwargs):
        """Qisman yangilash (faqat berilgan maydonlar)"""
        return self.partial_update(request, *args, **kwargs)



# ✅ Statistika (faqat admin uchun)
class StatsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        data = {
            "total_users": User.objects.count(),
            "admins": User.objects.filter(role="admin").count(),
            "staffs": User.objects.filter(role="staff").count(),
            "guests": User.objects.filter(role="guest").count(),
        }
        return Response(data, status=status.HTTP_200_OK)
