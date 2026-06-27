from . import views
from .views import api_login
from .views import api_register
from . import admin_views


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
    path('api/send-code/', views.send_code_view, name='send_code'),
    path('api/verify-code/', views.verify_code_view, name='verify_code'),
    path('api/forgot-password-send/', views.forgot_password_send_code, name='forgot_password_send'),
    path('reset-password/<str:token>/', views.reset_password_page, name='reset_password_page'),
    path('api/save-new-password/', views.save_new_password, name='save_new_password'),
    path('logout/', views.logout_view, name='logout'),
    path('error/', views.error_page_view, name='error'),
    path('pEdit/', views.profile_edit_view, name='pEdit'),
    path('pMAuto/', views.my_cars_view, name='my_cars'),
    path('my-cars/delete/<int:car_id>/', views.delete_car_view, name='delete_car'),
    path('pMSelected/', views.favorites_view, name='favorites'),
    path('favorite/toggle/<int:car_id>/', views.toggle_favorite_view, name='toggle_favorite'),
    path('favorite/remove/<int:car_id>/', views.remove_favorite_view, name='remove_favorite'),
    path('panel/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('panel/management/', admin_views.admin_management, name='admin_management'),
    path('panel/car/delete/<int:car_id>/', admin_views.delete_car_action, name='delete_car_action'),
    path('panel/user/toggle-active/<int:user_id>/', admin_views.toggle_user_active, name='toggle_user_active'),
    path('panel/user/toggle-staff/<int:user_id>/', admin_views.toggle_user_staff, name='toggle_user_staff'),
    path('panel/car/edit/<int:car_id>/', admin_views.edit_car, name='edit_car'),
    path('panel/user/edit/<int:user_id>/', admin_views.edit_user, name='edit_user'),
    path('panel/google-login/', views.google_login_redirect, name='google_login_redirect'),
    path('panel/google-callback/', views.google_callback, name='google_callback'),
    path('panel/tg-callback/', views.telegram_callback, name='telegram_callback'),
    path('search/', views.car_search_view, name='car_search')

]

handler404 = 'cars.views.custom_page_not_found_view'