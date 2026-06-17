from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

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


