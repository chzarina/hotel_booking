from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .tasks import recommend_for_user

class RecommendationView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        # synchronous simple heuristic for demo (and trigger async task)
        user = request.user
        recommended = recommend_for_user(user.id, limit=5)
        # also trigger async recompute
        recommend_for_user.delay(user.id, 5)
        return Response({'recommended_room_ids': recommended})
