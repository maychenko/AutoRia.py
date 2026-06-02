from django.urls import path
from . import views

urlpatterns = [
    path('', views.holovna_storinka, name='home'),
]