from django.urls import path
from . import views
from django.urls import path, include
urlpatterns = [
    path('', views.home_view, name='home'),
    path('car/<int:pk>/', views.car_detail, name='car_detail'),
    path('login/', views.login_view, name='login'),
    path('profile/', views.profile_view, name='profile'),
    path('sell/', views.sell_car_view, name='sell_car'),
]