import json
import os
import uuid
import boto3
from botocore.config import Config
from django.http import Http404, JsonResponse
from django.shortcuts import render, redirect
from django.db import connection
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django.views.decorators.csrf import csrf_exempt
from .models import (
    Brand, CarModel, City, Generation,
    Region, TransportType, UserProfile,

)


# ─── Тимчасові дані ────────────────────────────────
CARS = {
    1: {
        'id': 1,
        'brand': 'Porsche',
        'model': '911',
        'year': 2006,
        'price_usd': '62 000',
        'price_uah': '2 733 580',
        'mileage': '80 тис. км',
        'fuel': 'Бензин, 3.8 л',
        'transmission': 'Автомат',
        'city': 'Київ',
        'color': 'Чорний',
        'vin': 'WP0ZZZ99Z6S735807',
        'plate': 'КА 3906 АТ',
        'date': '21 день тому',
        'photo': 'https://cdn1.riastatic.com/photosnew/auto/photo/porsche_911__628430591fx.jpg',
    },
}


# ─── Головна сторінка ────────────────────────────────────────────────────────
def home_view(request):
    cars_list = []
    with connection.cursor() as cursor:
        cursor.execute("""
                    SELECT 
                        c.id,
                        cb.name  AS brand,
                        cm.name  AS model,
                        c.year_produced AS year,
                        c.price,
                        c.mileage,
                        cc.name  AS city,
                        COALESCE(f.name, 'Не вказано') AS fuel_name,
                        COALESCE(t.name, 'Не вказано') AS trans_name,
                        (SELECT image_url FROM car_images
                         WHERE car_id = c.id
                         ORDER BY is_main DESC, id ASC LIMIT 1) AS photo
                    FROM cars c
                    LEFT JOIN cars_brand    cb ON cb.id::text = c.brand
                    LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
                    LEFT JOIN cars_city     cc ON cc.id::text = c.city
                    LEFT JOIN car_specifications cs ON cs.model_id::text = c.model
                    LEFT JOIN fuel_types         f  ON f.id = cs.fuel_id
                    LEFT JOIN transmission_types t  ON t.id = cs.transmission_id
                    ORDER BY c.id DESC;
                """)
        columns = [col[0] for col in cursor.description]
        for row in cursor.fetchall():
            car_dict = dict(zip(columns, row))
            car_dict['mileage'] = f"{car_dict['mileage']} тис. км" if car_dict.get('mileage') else "Без пробігу"
            car_dict['price_uah'] = int(car_dict['price']) * 45 if car_dict.get('price') else 0
            car_dict['date'] = "Нещодавно"
            cars_list.append(car_dict)

    return render(request, 'cars/holovna.html', {'cars': cars_list})


# ─── Деталі авто ─────────────────────────────────────────────────────────────
def car_detail(request, pk):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                c.*,
                f.name   AS fuel_name,
                t.name   AS transmission_name,
                cg.name  AS generation_name,
                m.name   AS modification_name,
                tl.name  AS trim_name
            FROM cars c
            -- 1. Находим ID модели по её текстовому названию из таблицы cars
            LEFT JOIN cars_carmodel cm ON cm.name = c.model

            -- 2. Через найденную модель выходим на её спецификации (топливо и коробка)
            LEFT JOIN car_specifications cs ON cs.model_id = cm.id
            LEFT JOIN fuel_types         f  ON f.id = cs.fuel_id
            LEFT JOIN transmission_types t  ON t.id = cs.transmission_id

            -- 3. Выходим на поколения, привязанные к этой модели
            LEFT JOIN cars_generation    cg ON cg.model_id = cm.id

            -- 4. Подтягиваем модификации и комплектации, если они связаны с этим поколением
            LEFT JOIN cars_modification  m  ON m.generation_id = cg.id
            LEFT JOIN cars_trimlevel     tl ON tl.generation_id = cg.id
            WHERE c.id = %s
            LIMIT 1;
        """, [pk])

        row = cursor.fetchone()
        if not row:
            raise Http404("Машина не знайдена")

        columns = [col[0] for col in cursor.description]
        car = dict(zip(columns, row))

        # Форматирование цен и пробега
        car['year'] = car.get('year_produced')
        car['price_usd'] = car.get('price', 0)
        car['price_uah'] = int(car['price_usd']) * 45 if car['price_usd'] else 0

        if car.get('mileage') and 'км' not in str(car['mileage']):
            car['mileage'] = f"{car['mileage']} тис. км"
        elif not car.get('mileage'):
            car['mileage'] = 'Без пробігу'

        # Мапинг имен (берем напрямую из c.brand/model/city/region, так как там уже текст)
        car['brand'] = car.get('brand') or 'Не вказано'
        car['model'] = car.get('model') or 'Не вказано'
        car['city'] = car.get('city') or 'Не вказано'
        car['region'] = car.get('region') or 'Не вказано'

        # Если из спецификаций что-то пришло — берем, если нет — оставляем дефолт из c.fuel
        car['fuel'] = car.get('fuel_name') or car.get('fuel') or 'Не вказано'
        car['transmission'] = car.get('transmission_name') or car.get('transmission') or 'Не вказано'

        car['generation'] = car.get('generation_name')
        car['modification'] = car.get('modification_name')
        car['trim_level'] = car.get('trim_name')

        # Получаем картинки
        cursor.execute("""
            SELECT image_url FROM car_images
            WHERE car_id = %s
            ORDER BY is_main DESC, id ASC;
        """, [pk])
        images_rows = cursor.fetchall()
        car['images_list'] = [img[0] for img in images_rows]
        car['photo'] = car['images_list'][0] if car['images_list'] else '/static/cars/images/no-photo.png'

    return render(request, 'cars/car_detail.html', {'car': car})


# ─── Логін / Профіль ─────────────────────────────────────────────────────────
def login_view(request):
    return render(request, 'cars/login.html')


def profile_view(request):
    return render(request, 'cars/profile.html')


# ─── Завантаження фото в Cloudflare R2 ───────────────────────────────────────
def upload_to_cloudflare(file_object):
    bucket_name = 'pic'
    public_custom_domain = "https://pub-2cf8093410384dd9ade98fbb371cdfda.r2.dev"
    account_id = "91f1858c8369743dd14d3d019808380b"
    endpoint_url = f"https://{account_id}.r2.cloudflarestorage.com"

    s3 = boto3.client(
        's3',
        endpoint_url=endpoint_url,
        aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'),
        config=Config(signature_version='s3v4')
    )

    try:
        file_ext = os.path.splitext(file_object.name)[1]
        unique_filename = f"Image/{uuid.uuid4()}{file_ext}"
        file_object.seek(0)

        s3.upload_fileobj(
            file_object,
            bucket_name,
            unique_filename,
            ExtraArgs={'ContentType': file_object.content_type}
        )

        url = f"{public_custom_domain}/{unique_filename}"
        print(f"Фото завантажено: {url}")
        return url

    except Exception as e:
        print(f" Upload Error: {e}")
        return None


def sell_car_view(request):
    if request.method == 'POST':
        images = request.FILES.getlist('images')

        transport_type = request.POST.get('transport_type', '')
        brand = request.POST.get('brand', '')
        model = request.POST.get('model', '')

        year_produced = int(request.POST.get('year_produced', 0)) if request.POST.get('year_produced') else 0
        mileage = int(request.POST.get('mileage', 0)) if request.POST.get('mileage') else None


        body_type = request.POST.get('body_type', '')
        region = request.POST.get('region', '')

        city = request.POST.get('city', '')
        vin_code = request.POST.get('vin_code', '')
        is_owner = request.POST.get('is_owner') == 'on'
        description = request.POST.get('description', '')
        no_autobusiness = request.POST.get('no_autobusiness') == 'on'

        color = request.POST.get('color', '')
        is_metallic = request.POST.get('is_metallic') == 'on'
        imported_from = request.POST.get('imported_from', '')
        accident_history = request.POST.get('accident_history', '')
        paint_condition = request.POST.get('paint_condition', '')
        technical_condition = request.POST.get('technical_condition', '')

        opt_conditioner = request.POST.get('air_conditioning', '')
        opt_window_lifters = request.POST.get('electric_windows', '')
        opt_interior_materials = request.POST.get('interior_material', '')
        opt_interior_color = request.POST.get('interior_color', '')
        opt_power_steering = request.POST.get('steering_amplifier', '')
        opt_steering_adjustment = request.POST.get('steering_adjustment', '')
        opt_spare_wheel = request.POST.get('spare_wheel', '')
        opt_headlights = request.POST.get('headlights', '')
        opt_seat_height_adj = request.POST.get('seat_height_adjustment', '')
        opt_seat_memory = request.POST.get('seat_memory', '')
        opt_seat_heating = request.POST.get('seat_heating', '')
        opt_seat_ventilation = request.POST.get('seat_ventilation', '')

        price = float(request.POST.get('price', 0)) if request.POST.get('price') else 0.0
        currency = request.POST.get('currency', '$')
        price_not_cleared = request.POST.get('not_cleared') == 'on'
        price_bargain = request.POST.get('possible_bargain') == 'on'
        price_exchange = request.POST.get('possible_exchange') == 'on'
        price_parts = request.POST.get('installment') == 'on'

        seller_phone = request.POST.get('phone', '')
        youtube_link = request.POST.get('youtube_link', '')

        checkboxes_data = {
            "comfort": request.POST.getlist('comfort'),
            "parking": request.POST.getlist('parking'),
            "multimedia": request.POST.getlist('multimedia'),
            "optics": request.POST.getlist('optics'),
            "safety": request.POST.getlist('safety'),
            "status": request.POST.getlist('status'),
            "body": request.POST.getlist('body'),
            "airbags": request.POST.getlist('airbags'),
            "extra_equipment": request.POST.getlist('extra_equipment'),
        }

        # ── Зберігаємо авто в БД ──────────────────────────────────────────────
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO cars (
                    transport_type, brand, model, year_produced, mileage, body_type, region, city, vin_code, is_owner,
                    description, no_autobusiness, color, is_metallic, imported_from, accident_history, paint_condition,
                    technical_condition, opt_conditioner, opt_window_lifters, opt_interior_materials, opt_interior_color,
                    opt_power_steering, opt_steering_adjustment, opt_spare_wheel, opt_headlights, opt_seat_height_adj,
                    opt_seat_memory, opt_seat_heating, opt_seat_ventilation, features_checkboxes,
                    price, currency, price_not_cleared, price_bargain, price_exchange, price_parts,
                    seller_phone, youtube_link
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s
                ) RETURNING id;
            """, [
                transport_type, brand, model, year_produced, mileage,body_type, region, city, vin_code, is_owner,
                description, no_autobusiness, color, is_metallic, imported_from, accident_history, paint_condition,
                technical_condition, opt_conditioner, opt_window_lifters, opt_interior_materials, opt_interior_color,
                opt_power_steering, opt_steering_adjustment, opt_spare_wheel, opt_headlights, opt_seat_height_adj,
                opt_seat_memory, opt_seat_heating, opt_seat_ventilation, json.dumps(checkboxes_data),
                price, currency, price_not_cleared, price_bargain, price_exchange, price_parts,
                seller_phone, youtube_link
            ])
            new_car_id = cursor.fetchone()[0]
            print(f"Авто збережено з id={new_car_id}")

        # ── Завантажуємо фото в R2 і зберігаємо URL в БД ─────────────────────
        for index, image_file in enumerate(images):
            url = upload_to_cloudflare(image_file)
            if url:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO car_images (car_id, image_url, is_main) VALUES (%s, %s, %s);",
                        [new_car_id, url, (index == 0)]
                    )
                    print(f"Фото {index + 1} збережено в БД")
            else:
                print(f" Фото {index + 1} не завантажилось")

        return redirect('profile')

    # ── GET запит — показуємо форму ───────────────────────────────────────────
    context = {
        'transport_types': TransportType.objects.all(),
        'regions': Region.objects.all(),
        'years': range(2026, 1899, -1),
    }
    return render(request, 'cars/sell_car.html', context)


# ─── API endpoints ────────────────────────────────────────────────────────────
def get_brands(request):
    transport_type_id = request.GET.get('transport_type_id')
    brands = Brand.objects.filter(transport_type_id=transport_type_id).values('id', 'name')
    return JsonResponse(list(brands), safe=False)


def get_models(request):
    brand_id = request.GET.get('brand_id')
    if brand_id:
        try:
            models = CarModel.objects.filter(brand__id=int(brand_id)).values(
                'id',
                'name',
                'image_url',

            )

            models_list = list(models)
            for m in models_list:

                if m['image_url'] is None:
                    m['image_url'] = ""

                m['fuel_id'] = m.get('specifications__fuel_id') or 0
                m['transmission_id'] = m.get('specifications__transmission_id') or 0

            return JsonResponse(models_list, safe=False)
        except (ValueError, TypeError):
            return JsonResponse([], safe=False)
    return JsonResponse([], safe=False)


def get_generations_api(request):
    model_id = request.GET.get('model_id')
    gens = Generation.objects.filter(model_id=model_id).values('id', 'name', 'years', 'image_url')
    return JsonResponse(list(gens), safe=False)


def get_cities(request):
    region_id = request.GET.get('region_id')
    cities = City.objects.filter(region_id=region_id).values('id', 'name')
    return JsonResponse(list(cities), safe=False)


def upload_avatar(request):
    if request.method == 'POST' and request.FILES.get('avatar'):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        profile.avatar = request.FILES.get('avatar')
        profile.save()
        return redirect('profile')
    return render(request, 'upload_form.html')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def example_view(request):
    user_data = {
        "username": request.user.username,
        "email": request.user.email,
        "message": "Ти авторизований через JWT"
    }
    return Response(user_data)


from django.contrib.auth import authenticate
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


@api_view(['POST'])
@permission_classes([AllowAny])  # Разрешаем доступ всем, чтобы получить токен
def api_login(request):
    email = request.data.get('email')
    password = request.data.get('password')

    # Django authenticate использует поле 'username'.
    # Если ты используешь email как логин, убедись, что модель User настроена правильно
    user = authenticate(username=email, password=password)

    if user:
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    return Response({'error': 'Невірні дані'}, status=401)


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_profile_data(request):
    # Тут Django сам берет юзера из JWT-токена
    user = request.user
    return Response({
        "username": user.username,
        "email": user.email,
        "message": "Данные успешно получены!"
    })



from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    first_name = request.data.get('first_name')
    last_name = request.data.get('last_name')
    email = request.data.get('email')
    password = request.data.get('password') # В идеале передавай его тоже

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Цей email вже зайнятий'}, status=400)

    user = User.objects.create_user(
        username=email, # Используем email как логин
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name
    )
    return Response({'message': 'Користувача успішно створено!'})


from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['POST'])
def api_send_code(request):
    email = request.data.get('email')
    print(f"Код відправлений на {email}")
    return Response({"status": "code_sent"})


import random
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json


@csrf_exempt
def send_code_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        code = str(random.randint(100000, 999999))

        # Сохраняем код в кэш на 5 минут
        cache.set(f'code_{email}', code, 300)

        send_mail(
            'Ваш код підтвердження',
            f'Ваш код: {code}',
            'noreply@autoria.com',
            [email],
        )
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'invalid method'}, status=400)