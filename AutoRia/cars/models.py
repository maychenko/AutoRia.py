from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import pre_delete

import random

class Car(models.Model):
    transport_type = models.CharField(max_length=255)
    brand = models.CharField(max_length=255)
    model = models.CharField(max_length=255)
    year_produced = models.IntegerField()
    mileage = models.IntegerField()
    body_type = models.CharField(max_length=255)

    region = models.CharField(max_length=255)
    city = models.CharField(max_length=255)
    is_owner = models.BooleanField()
    seller_phone = models.CharField(max_length=255)

    accident_history = models.CharField(max_length=255)
    paint_condition = models.CharField(max_length=255)
    technical_condition = models.CharField(max_length=255)

    opt_conditioner = models.CharField(max_length=255)
    opt_window_lifters = models.CharField(max_length=255)
    opt_power_steering = models.CharField(max_length=255)
    opt_headlights = models.CharField(max_length=255)

    price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10)
    price_not_cleared = models.BooleanField()
    price_bargain = models.BooleanField()

    class Meta:
        db_table = 'cars'
        managed = False



def generate_client_id():
    return random.randint(10000000, 99999999)


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.CharField(max_length=500, blank=True, null=True)
    custom_id = models.IntegerField(blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)

    # ВОТ ЭТИ ДВА ПОЛЯ ДОБАВЛЯЕМ:
    region = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.user.username

class TransportType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Brand(models.Model):
    transport_type = models.ForeignKey(TransportType, on_delete=models.CASCADE, related_name='brands')
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ('transport_type', 'name')

    def __str__(self):
        return f"{self.name} ({self.transport_type.name})"


class CarModel(models.Model):
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='models')
    name = models.CharField(max_length=100)
    image_url = models.URLField(max_length=500, blank=True, null=True)

    class Meta:
        unique_together = ('brand', 'name')

    def __str__(self):
        return self.name


class Region(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class City(models.Model):
    name = models.CharField(max_length=100)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='cities')

    def __str__(self):
        return self.name

class Generation(models.Model):
        name = models.CharField(max_length=255)
        image_url = models.URLField()
        model = models.ForeignKey('CarModel', on_delete=models.CASCADE, related_name='generations')

        class Meta:
            db_table = 'cars_generation'
            managed = False

class Modification(models.Model):
    generation = models.ForeignKey(Generation, on_delete=models.CASCADE, related_name='modifications')
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class TrimLevel(models.Model):
    generation = models.ForeignKey(Generation, on_delete=models.CASCADE, related_name='trim_levels')
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name



class CarImage(models.Model):

    car = models.ForeignKey(Car, on_delete=models.CASCADE, db_column='car_id', related_name='images')
    image_url = models.TextField()
    is_main = models.BooleanField()

    class Meta:
        db_table = 'car_images'
        managed = False

    def __str__(self):
        return self.image_url


class FuelTypes(models.Model):
    name = models.CharField(max_length=255)
    class Meta:
        db_table = 'fuel_types'
        managed = False

class TransmissionTypes(models.Model):
    name = models.CharField(max_length=255)
    class Meta:
        db_table = 'transmission_types'
        managed = False


class CarSpecifications(models.Model):

    car = models.OneToOneField(Car, on_delete=models.CASCADE, db_column='model_id', related_name='specifications')
    fuel = models.ForeignKey('FuelTypes', on_delete=models.CASCADE, db_column='fuel_id')
    transmission = models.ForeignKey('TransmissionTypes', on_delete=models.CASCADE, db_column='transmission_id')

    class Meta:
        db_table = 'car_specifications'
        managed = False


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile = UserProfile
        profile = Profile.objects.create(user=instance)
        profile.custom_id = f"123{instance.id}"
        profile.save()

from django.db.models.signals import pre_delete
from django.dispatch import receiver
from django.contrib.auth.models import User

@receiver(pre_delete, sender=User)
def delete_user_profile(sender, instance, **kwargs):
    # Пытаемся найти и удалить профиль перед удалением пользователя
    try:
        if hasattr(instance, 'profile'):
            instance.profile.delete()
    except Exception as e:
        print(f"Ошибка при удалении профиля: {e}")