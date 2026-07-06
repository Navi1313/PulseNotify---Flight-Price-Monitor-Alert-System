from rest_framework import status, views, permissions
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .serializers import RegisterSerializer

class RegisterView(views.APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            
            # The profile is auto-created by post_save signal
            role = user.profile.role if hasattr(user, 'profile') else 'user'
            
            return Response({
                "username": user.username,
                "access": str(refresh.access_token),
                "role": role
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(views.APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        
        user = authenticate(username=username, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                "access": str(refresh.access_token)
            }, status=status.HTTP_200_OK)
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

import random
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from rest_framework.permissions import IsAuthenticated
from .models import PriceAlert
from .serializers import PriceAlertSerializer

MOCK_PRICES = {
    'DEL-BOM': (3000, 7000),
    'BLR-HYD': (1500, 4000),
    'DEL-BLR': (4000, 9000),
    'BOM-GOA': (2000, 5000),
}

def get_flight_price(request):
    route = request.GET.get('route', '')
    price_range = MOCK_PRICES.get(route)
    if not price_range:
        return JsonResponse({'error': 'Route not found'}, status=404)
    price = random.randint(*price_range)
    return JsonResponse({'route': route, 'price': price})

class AlertListCreateView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        alerts = PriceAlert.objects.filter(user=request.user)
        serializer = PriceAlertSerializer(alerts, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PriceAlertSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AlertDeleteView(views.APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        alert = get_object_or_404(PriceAlert, id=id)
        if alert.user != request.user:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        alert.status = PriceAlert.Status.INACTIVE
        alert.save()
        return Response({"status": "inactive"}, status=status.HTTP_200_OK)

from django.db.models import Count
from .permissions import IsAdminUser
from .models import NotificationLog

class AdminSummaryView(views.APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        total_alerts = PriceAlert.objects.count()
        active_alerts = PriceAlert.objects.filter(status=PriceAlert.Status.ACTIVE).count()
        triggered_alerts = PriceAlert.objects.filter(status=PriceAlert.Status.TRIGGERED).count()
        
        total_notifications = NotificationLog.objects.count()
        
        top_routes = PriceAlert.objects.values('origin', 'destination').annotate(
            alert_count=Count('id')
        ).order_by('-alert_count')[:10]
        
        top_routes_data = [
            {"route": f"{item['origin']}-{item['destination']}", "alert_count": item['alert_count']}
            for item in top_routes
        ]
        
        return Response({
            "total_alerts": total_alerts,
            "active_alerts": active_alerts,
            "triggered_alerts": triggered_alerts,
            "total_notifications": total_notifications,
            "top_routes": top_routes_data
        })
