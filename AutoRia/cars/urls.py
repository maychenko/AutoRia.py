from . import views
from .views import api_login
from .views import api_register

from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
urlpatterns = [
    path('', views.home_view, name='home'),
    path('car/<int:pk>/', views.car_detail, name='car_detail'),
    path('login/', views.login_view, name='login'),
    path('profile/', views.profile_view, name='profile'),
    path('sell/', views.sell_car_view, name='sell_car'),
    path('api/get-brands/', views.get_brands, name='get_brands_api'),
    path('api/get-models/', views.get_models, name='get_models_api'),
    path('api/get-cities/', views.get_cities, name='get_cities'),
    path('api/get-generations/', views.get_generations_api, name='get_generations'),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/login/', api_login, name='api_login'),
    path('api/my-profile-data/', views.my_profile_data, name='my_profile_data'),
    path('api/register/', api_register, name='api_register'),
    path('api/send-code/', views.send_code_view, name='send_code')
]