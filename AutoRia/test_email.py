import os
import django
from django.core.mail import send_mail

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AutoRia.settings') # Проверь имя проекта
django.setup()

send_mail(
    'Тест відправки',
    'Якщо ти це читаєш — SMTP налаштовано вірно!',
    'makoqwertyqwerty@gmail.com',
    ['marcevmay2202@gmail.com'],
)
print("Лист відправлено!")