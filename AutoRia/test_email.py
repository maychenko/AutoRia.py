import os
import django
from django.core.mail import send_mail

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AutoRia.settings')
django.setup()

send_mail(
    'Тест відправки',
    'SMTP налаштовано вірно',
    'makoqwertyqwerty@gmail.com',
    ['marcevmay2202@gmail.com'],
)
print("Лист відправлено!")