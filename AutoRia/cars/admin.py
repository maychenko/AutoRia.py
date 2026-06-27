from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import (
    UserProfile, TransportType, Brand, CarModel,
    Region, City, Generation, Modification, TrimLevel,
    Car, CarImage
)

admin.site.unregister(User)

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')

class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 1

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('id', 'brand', 'model', 'year_produced', 'price', 'seller_phone')
    list_filter = ('brand', 'year_produced', 'transport_type')
    inlines = [CarImageInline]
    fieldsets = (
        ('Основне', {
            'fields': ('transport_type', 'brand', 'model', 'year_produced', 'mileage', 'body_type')
        }),
        ('Локація та власник', {
            'fields': ('region', 'city', 'seller_phone', 'is_owner')
        }),
        ('Стан та історія', {
            'fields': ('accident_history', 'paint_condition', 'technical_condition')
        }),
        ('Опції', {
            'fields': ('opt_conditioner', 'opt_window_lifters', 'opt_power_steering', 'opt_headlights'),
            'classes': ('collapse',)
        }),
        ('Ціна', {
            'fields': ('price', 'currency', 'price_not_cleared', 'price_bargain')
        }),
    )


from django.utils.html import format_html


@admin.register(CarImage)
class CarImageAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'car', 'is_main')

    def image_preview(self, obj):
    
        return format_html('<img src="{}" style="max-height: 50px;" />', obj.image_url)

    image_preview.short_description = 'Превю'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'avatar')
    search_fields = ('user__username',)

@admin.register(TransportType)
class TransportTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'transport_type')
    list_filter = ('transport_type',)
    search_fields = ('name',)

@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand')
    list_filter = ('brand',)
    search_fields = ('name',)

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'region')
    list_filter = ('region',)
    search_fields = ('name',)

@admin.register(Generation)
class GenerationAdmin(admin.ModelAdmin):
    list_display = ('name', 'model')
    list_filter = ('model',)
    search_fields = ('name',)

@admin.register(Modification)
class ModificationAdmin(admin.ModelAdmin):
    list_display = ('name', 'generation')
    list_filter = ('generation',)

@admin.register(TrimLevel)
class TrimLevelAdmin(admin.ModelAdmin):
    list_display = ('name', 'generation')
    list_filter = ('generation',)
