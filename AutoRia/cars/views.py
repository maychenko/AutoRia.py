import json
import uuid
import os
import boto3
import random
from botocore.config import Config
from django.http import Http404
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import  permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.core.cache import cache
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import SellCarForm
from django.utils import timezone
from django.db import connection
import requests
import urllib.parse
from django.shortcuts import redirect
import hashlib
import hmac
import time
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from .queries import (
    get_user_cars,
    delete_user_car,
    get_user_favorites,
    toggle_favorite,
    remove_from_favorites
)
from .models import (
    Brand, CarModel, City, Generation,
    Region, TransportType, UserProfile,
    Car
)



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



def home_view(request):
    cars_list = []
    with connection.cursor() as cursor:
        cursor.execute("""
                    SELECT DISTINCT ON (c.id)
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

    # === НАПОЛНЯЕМ ДАННЫЕ ДЛЯ БЫСТРОГО ПОИСКА ===
    # Вытаскиваем уникальные текстовые типы транспорта, которые уже есть у машин
    # Или, если у тебя есть заполненная модель TransportType, используй: TransportType.objects.all()
    transport_types = [t[0] for t in Car.objects.values_list('transport_type').distinct() if t[0]]
    if not transport_types:
        transport_types = ["Легкові"] # дефолт, если база пустая

    context = {
        'cars': cars_list,
        'transport_types': transport_types,
        'brands': Brand.objects.all().order_by('name'),
        'regions': Region.objects.all().order_by('name'),
    }

    return render(request, 'cars/holovna.html', context)



def car_detail(request, pk):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                c.*,
                cb.name  AS brand_name,
                cm.name  AS model_name,
                cc.name  AS city_name,
                cr.name  AS region_name,
                f.name   AS fuel_name,
                t.name   AS transmission_name,
                cg.name  AS generation_name,
                m.name   AS modification_name,
                tl.name  AS trim_name,

                -- Данні користувача з auth_user
                u.first_name AS seller_first_name,
                u.last_name  AS seller_last_name,
                u.date_joined AS seller_registered,
                
                -- Аватарка та телефон з твого профілю cars_userprofile
                p.avatar     AS seller_avatar,
                p.phone_number AS seller_phone_profile

            FROM cars c

            LEFT JOIN cars_brand    cb ON cb.id::text = c.brand
            LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
            LEFT JOIN cars_city     cc ON cc.id::text = c.city
            LEFT JOIN cars_region   cr ON cr.id::text = c.region

            LEFT JOIN car_specifications cs ON cs.model_id::text = c.model
            LEFT JOIN fuel_types         f  ON f.id = cs.fuel_id
            LEFT JOIN transmission_types t  ON t.id = cs.transmission_id

            LEFT JOIN cars_generation    cg ON cg.model_id = cm.id
            LEFT JOIN cars_modification  m  ON m.generation_id = cg.id
            LEFT JOIN cars_trimlevel     tl ON tl.generation_id = cg.id

            -- Зв'язуємо машину з користувачем
            LEFT JOIN auth_user u ON c.user_id = u.id
            -- Зв'язуємо користувача з його профілем за реальною назвою таблиці
            LEFT JOIN cars_userprofile p ON u.id = p.user_id

            WHERE c.id = %s
            LIMIT 1;
        """, [pk])

        row = cursor.fetchone()
        if not row:
            raise Http404("Машина не знайдена")

        columns = [col[0] for col in cursor.description]
        car = dict(zip(columns, row))

        car['brand'] = car.get('brand_name') or 'Не вказано'
        car['model'] = car.get('model_name') or 'Не вказано'
        car['city'] = car.get('city_name') or 'Не вказано'
        car['region'] = car.get('region_name') or 'Не вказано'

        car['fuel'] = car.get('fuel_name') or 'Не вказано'
        car['transmission'] = car.get('transmission_name') or 'Не вказано'

        car['year'] = car.get('year_produced')
        car['price_usd'] = car.get('price', 0)
        car['price_uah'] = int(car['price_usd']) * 45 if car['price_usd'] else 0

        if car.get('mileage') and 'км' not in str(car['mileage']):
            car['mileage'] = f"{car['mileage']} тис. км"
        elif not car.get('mileage'):
            car['mileage'] = 'Без пробігу'

        car['generation'] = car.get('generation_name')
        car['modification'] = car.get('modification_name')
        car['trim_level'] = car.get('trim_name')

        if car.get('seller_first_name'):
            car['seller_name_display'] = f"{car['seller_first_name']} {car.get('seller_last_name', '')}".strip()
        else:
            car['seller_name_display'] = car.get('username') or "Продавець"

        raw_phone = car.get('seller_phone_profile') or car.get('seller_phone') or ""
        clean_phone = ''.join(c for c in str(raw_phone) if c.isdigit())

        if clean_phone:
            car['full_phone'] = f"+{clean_phone}" if not clean_phone.startswith('+') else clean_phone

            if len(clean_phone) >= 9:
                car['masked_phone'] = f"({clean_phone[-10:-7]}) XXX XX XX"
            else:
                car['masked_phone'] = "Показати телефон"
        else:
            car['full_phone'] = ""
            car['masked_phone'] = "Номер не вказано"

        if car.get('seller_registered'):
            years = timezone.now().year - car['seller_registered'].year
            car['seller_experience'] = f"{years if years > 0 else 1}+ років"
        else:
            car['seller_experience'] = "1+ років"

        cursor.execute("""
                        SELECT image_url FROM car_images
                        WHERE car_id = %s
                        ORDER BY is_main DESC, id ASC;
                    """, [pk])
        images_rows = cursor.fetchall()

        # Полный список всех картинок для галереи (оставляем как есть)
        car['images_list'] = [img[0] for img in images_rows]

        # Исправляем: берем только первую картинку как основную (если она есть)
        if car['images_list']:
            car['photo'] = car['images_list'][0]
        else:
            car['photo'] = ""  # Или путь к дефолтной заглушке, если фото нет

        return render(request, 'cars/car_detail.html', {'car': car})


def login_view(request):
    return render(request, 'cars/login.html')


def profile_view(request):
    return render(request, 'cars/profile.html')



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



@login_required(login_url='/login/')
def sell_car_view(request):

    if request.method == 'POST':
        last_submit = request.session.get('last_car_submit_time', 0)
        current_time = time.time()

        if current_time - last_submit < 5:
            return JsonResponse({
                'success': False,
                'errors': {
                    'general': ['Оголошення вже обробляється. Будь ласка, зачекайте кілька секунд...']
                }
            }, status=200)

        form = SellCarForm(request.POST, request.FILES)

        if form.is_valid():
            images = request.FILES.getlist('images')

            if not images:
                return JsonResponse({
                    'success': False,
                    'errors': {
                        'images': ['Додайте хоча б одну фотографію вашого авто']
                    }
                }, status=200)

            request.session['last_car_submit_time'] = current_time

            d = form.cleaned_data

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

            currency = request.POST.get('currency', '$')
            price_not_cleared = request.POST.get('not_cleared') == 'on'
            price_bargain = request.POST.get('possible_bargain') == 'on'
            price_exchange = request.POST.get('possible_exchange') == 'on'
            price_parts = request.POST.get('installment') == 'on'
            seller_phone = request.POST.get('seller_phone', '')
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

            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO cars (
                        transport_type, brand, model, year_produced, mileage, body_type, region, city, vin_code, is_owner,
                        description, no_autobusiness, color, is_metallic, imported_from, accident_history, paint_condition,
                        technical_condition, opt_conditioner, opt_window_lifters, opt_interior_materials, opt_interior_color,
                        opt_power_steering, opt_steering_adjustment, opt_spare_wheel, opt_headlights, opt_seat_height_adj,
                        opt_seat_memory, opt_seat_heating, opt_seat_ventilation, features_checkboxes,
                        price, currency, price_not_cleared, price_bargain, price_exchange, price_parts,
                        seller_phone, youtube_link, user_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) 
                    RETURNING id;
                """, [
                    d['transport_type'], d['brand'], d['model'], d['year_produced'], d['mileage'], d['body_type'],
                    d['region'], d['city'], vin_code, is_owner, description, no_autobusiness, color, is_metallic,
                    imported_from, accident_history, paint_condition, technical_condition, opt_conditioner,
                    opt_window_lifters, opt_interior_materials, opt_interior_color, opt_power_steering,
                    opt_steering_adjustment, opt_spare_wheel, opt_headlights, opt_seat_height_adj, opt_seat_memory,
                    opt_seat_heating, opt_seat_ventilation, json.dumps(checkboxes_data), d['price'], currency,
                    price_not_cleared, price_bargain, price_exchange, price_parts, seller_phone, youtube_link,
                    request.user.id
                ])
                new_car_id = cursor.fetchone()[0]

            for index, image_file in enumerate(images):
                url = upload_to_cloudflare(image_file)
                if url:
                    with connection.cursor() as cursor:
                        cursor.execute("""
                            INSERT INTO car_images (car_id, image_url, is_main) 
                            VALUES (%s, %s, %s);
                        """, [new_car_id, url, (index == 0)])

            return JsonResponse({'success': True})

        else:
            errors = {}
            for field, messages in form.errors.items():
                errors[field] = list(messages)

            if '__all__' in errors:
                for err in errors['__all__']:
                    if "images:" in err:
                        errors['images'] = [err.replace("images:", "").strip()]
                del errors['__all__']

            if not errors and not request.FILES.getlist('images'):
                errors['images'] = ['Додайте хоча б одну фотографію вашого авто']

            return JsonResponse({'success': False, 'errors': errors}, status=200)

    context = {
        'form': SellCarForm(),
        'transport_types': TransportType.objects.all(),
        'regions': Region.objects.all(),
        'years': range(2026, 1899, -1),
    }
    return render(request, 'cars/sell_car.html', context)


def get_brands(request):
    transport_type_id = request.GET.get('transport_type_id')

    if transport_type_id:
        brands = Brand.objects.filter(transport_type_id=transport_type_id).values('id', 'name').order_by('name')
    else:
        brands = Brand.objects.all().values('id', 'name').order_by('name')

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


@csrf_exempt
def api_login(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Некоректні дані запиту'}, status=400)

    email = data.get('email')
    password = data.get('password')

    # 1. Сначала проверяем, существует ли пользователь и активен ли он
    try:
        user_check = User.objects.get(email=email)
        if not user_check.is_active:
            # Если пользователь найден, но флаг is_active = False
            return JsonResponse({
                'status': 'error',
                'message': 'Ваш акаунт заблоковано адміністрацією за порушення правил.'
            }, status=403) # 403 Forbidden отлично подходит
    except User.DoesNotExist:
        # Если пользователя нет, не выдаем конкретики из соображений безопасности
        pass

    # 2. Если аккаунт активен (или его нет), проверяем пароль стандартным методом
    user = authenticate(request, username=email, password=password)

    if user is not None:
        login(request, user)
        return JsonResponse({'status': 'success'})
    else:
        return JsonResponse({
            'status': 'error',
            'message': 'Невірний e-mail або пароль.'
        }, status=401)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_profile_data(request):
    user = request.user
    return Response({
        "username": user.username,
        "email": user.email,
        "message": "Данные успешно получены!"
    })



@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    first_name = request.data.get('first_name')
    last_name = request.data.get('last_name')
    email = request.data.get('email')
    password = request.data.get('password')

    if not email or not password:
        return Response({'error': 'Email та пароль є обов’язковими'}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Цей email вже зареєстрований'}, status=400)


    try:
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        return Response({'message': 'Користувача успішно створено!'}, status=201)
    except Exception as e:
        return Response({'error': str(e)}, status=500)




@api_view(['POST'])
def api_send_code(request):
    email = request.data.get('email')
    print(f"Код відправлений на {email}")
    return Response({"status": "code_sent"})


@csrf_exempt
def send_code_view(request):
    if request.method == 'POST':
        form = SellCarForm(request.POST, request.FILES)
        data = json.loads(request.body)
        email = data.get('email')
        if User.objects.filter(email=email).exists():
            return JsonResponse({'status': 'error', 'message': 'Користувач з таким e-mail вже зареєстрований!'},
                                status=400)
        code = str(random.randint(100000, 999999))
        cache.set(f'code_{email}', code, 300)

        send_mail(
            'Ваш код підтвердження',
            f'Ваш код: {code}',
            'noreply@autoria.com',
            [email],
        )
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'invalid method'}, status=400)


@csrf_exempt
def verify_code_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        user_code = data.get('code')
        password = data.get('password')
        first_name = data.get('first_name', '')
        last_name = data.get('last_name', '')

        if User.objects.filter(email=email).exists():
            return JsonResponse({'status': 'error', 'message': 'Цей e-mail вже зареєстрований!'}, status=400)

        cached_code = cache.get(f'code_{email}')
        if cached_code and str(cached_code) == str(user_code):
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            login(request, user)
            cache.delete(f'code_{email}')
            return JsonResponse({'status': 'success'})

        return JsonResponse({'status': 'error', 'message': 'Невірний код!'}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def check_email_view(request):
    data = json.loads(request.body)
    email = data.get('email')
    exists = User.objects.filter(email=email).exists()
    return JsonResponse({'exists': exists})


@csrf_exempt
def forgot_password_send_code(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')

        if not User.objects.filter(email=email).exists():
            return JsonResponse({'status': 'error', 'message': 'Користувача не знайдено.'}, status=404)

        token = str(uuid.uuid4())
        cache.set(f'reset_token_{token}', email, 900)
        reset_link = f"http://127.0.0.1:8000/reset-password/{token}/"

        send_mail(
            'Відновлення пароля AUTO.RIA',
            f'Для відновлення пароля перейдіть за цим посиланням: {reset_link}',
            'noreply@autoria.com',
            [email],
        )
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'error': 'invalid method'}, status=400)



def reset_password_page(request, token):
    email = cache.get(f'reset_token_{token}')
    if not email:
        return render(request, 'cars/error.html', {
            'message': 'Посилання недійсне або вже було використане.'
        })
    return render(request, 'cars/reset_password.html', {'token': token})



@csrf_exempt
def save_new_password(request):
    data = json.loads(request.body)
    token = data.get('token')
    new_password = data.get('password')
    email = cache.get(f'reset_token_{token}')

    if email:
        user = User.objects.get(email=email)
        user.set_password(new_password)
        user.save()
        cache.delete(f'reset_token_{token}')
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error', 'message': 'Токен недійсний'}, status=400)


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def profile_view(request):
    return render(request, 'cars/profile.html')

def custom_page_not_found_view(request, exception):
    return render(request, 'cars/error.html', {'message': 'Сторінку не знайдено!'}, status=404)


def error_page_view(request):
    return render(request, 'cars/error.html', )




def search_results_view(request):
    transport_type = request.GET.get('transport_type') or None
    body_type = request.GET.get('body_type') or None
    brand = request.GET.get('brand') or None
    model = request.GET.get('model') or None

    year_min = request.GET.get('year_min') or None
    year_max = request.GET.get('year_max') or None

    price_min = request.GET.get('price_min') or None
    price_max = request.GET.get('price_max') or None

    region = request.GET.get('region') or None
    sort_by = request.GET.get('sort', 'ordinary')

    sql = """
        SELECT DISTINCT ON (c.id)
            c.id,
            cb.name  AS brand,
            cm.name  AS model,
            c.year_produced AS year_produced,
            c.price,
            c.mileage,
            c.body_type,
            c.transport_type,
            cc.name  AS city,
            cr.name  AS region,
            c.description,
            (SELECT image_url FROM car_images
             WHERE car_id = c.id
             ORDER BY is_main DESC, id ASC LIMIT 1) AS main_image_url
        FROM cars c
        LEFT JOIN cars_brand    cb ON cb.id::text = c.brand
        LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
        LEFT JOIN cars_city     cc ON cc.id::text = c.city
        LEFT JOIN cars_region   cr ON cr.id::text = c.region
        WHERE 1=1
    """
    params = []

    if transport_type is not None:
        sql += " AND c.transport_type = %s"
        params.append(transport_type)

    if body_type is not None:
        sql += " AND c.body_type = %s"
        params.append(body_type)

    if brand is not None:
        if str(brand).isdigit():
            sql += " AND cb.id = %s"
            params.append(int(brand))
        else:
            sql += " AND cb.name = %s"
            params.append(brand)

    if model is not None:
        if str(model).isdigit():
            sql += " AND cm.id = %s"
            params.append(int(model))
        else:
            sql += " AND cm.name = %s"
            params.append(model)

    if year_min is not None:
        sql += " AND c.year_produced >= %s"
        params.append(int(year_min))
    if year_max is not None:
        sql += " AND c.year_produced <= %s"
        params.append(int(year_max))

    if price_min is not None:
        sql += " AND c.price >= %s"
        params.append(float(price_min))
    if price_max is not None:
        sql += " AND c.price <= %s"
        params.append(float(price_max))

    if region is not None:
        if str(region).isdigit():
            sql += " AND cr.id = %s"
            params.append(int(region))
        else:
            sql += " AND cr.name = %s"
            params.append(region)

    if sort_by == 'price_asc':
        sql += " ORDER BY c.id DESC, c.price ASC"
    elif sort_by == 'price_desc':
        sql += " ORDER BY c.id DESC, c.price DESC"
    elif sort_by == 'year_asc':
        sql += " ORDER BY c.id DESC, c.year_produced ASC"
    elif sort_by == 'year_desc':
        sql += " ORDER BY c.id DESC, c.year_produced DESC"
    elif sort_by == 'mileage_asc':
        sql += " ORDER BY c.id DESC, c.mileage ASC"
    elif sort_by == 'mileage_desc':
        sql += " ORDER BY c.id DESC, c.mileage DESC"
    else:
        sql += " ORDER BY c.id DESC"

    cars_list = []
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        for row in cursor.fetchall():
            car_dict = dict(zip(columns, row))
            cars_list.append(car_dict)

    context = {
        'cars': cars_list,
        'current_sort': sort_by,
        'saved_filters': {
            'transport_type': transport_type,
            'body_type': body_type,
            'brand': brand,
            'model': model,
            'year_min': year_min,
            'year_max': year_max,
            'price_min': price_min,
            'price_max': price_max,
            'region': region,
        }
    }

    return render(request, 'cars/search.html', context)


def get_models_api(request):
    brand_id = request.GET.get('brand_id')
    models = CarModel.objects.filter(brand_id=brand_id).values('id', 'name')
    return JsonResponse(list(models), safe=False)

@login_required
def profile_edit_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.save()

        profile.phone_number = request.POST.get('phone_number', '')
        profile.region = request.POST.get('region')
        profile.city = request.POST.get('city')
        profile.save()

        if 'avatar' in request.FILES:
            avatar_file = request.FILES['avatar']
            uploaded_url = upload_to_cloudflare(avatar_file)
            if uploaded_url:
                profile.avatar = uploaded_url

        profile.save()
        return redirect('/pEdit/')

    user_region = profile.region
    cities = []
    if user_region and user_region.isdigit():
        cities = City.objects.filter(region_id=int(user_region))

    context = {
        'profile': profile,
        'regions': Region.objects.all(),
        'cities': cities
    }
    return render(request, 'cars/pEdit.html', context)



@login_required(login_url='login')
def my_cars_view(request):
    filters = {
        'brand': request.GET.get('brand', '').strip(),
        'model': request.GET.get('model', '').strip(),
        'price_from': request.GET.get('price_from', '').strip(),
        'price_to': request.GET.get('price_to', '').strip(),
    }

    is_filtered = any(filters.values())
    cars_list = get_user_cars(request.user.id, filters=filters)

    context = {
        'cars': cars_list,
        'account_email': request.user.email,
        'filters': filters,
        'is_filtered': is_filtered,
    }
    return render(request, 'cars/pMAuto.html', context)


@login_required(login_url='login')
@require_POST
def delete_car_view(request, car_id):
    delete_user_car(car_id, request.user.id)
    return redirect('my_cars')


@login_required(login_url='login')
def favorites_view(request):
    cars = get_user_favorites(request.user.id)
    context = {
        'cars': cars,
        'account_email': request.user.email
    }
    return render(request, 'cars/pMSelected.html', context)


@login_required(login_url='login')
@require_POST
def toggle_favorite_view(request, car_id):
    added = toggle_favorite(request.user.id, car_id)
    return JsonResponse({'status': 'success', 'added': added})


@login_required(login_url='login')
@require_POST
def remove_favorite_view(request, car_id):
    remove_from_favorites(request.user.id, car_id)
    return redirect('favorites')



from django.shortcuts import render
def google_login_redirect(request):
    """Редіректить користувача на сторінку логіну Google"""
    google_auth_url = "https://accounts.google.com/o/oauth2/v2/auth"
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": "http://127.0.0.1:8000/panel/google-callback/",
        "response_type": "code",
        "scope": "openid email profile",
    }
    url = f"{google_auth_url}?{urllib.parse.urlencode(params)}"
    return redirect(url)

def google_callback(request):
    """Обробляє відповідь від Google, створює або логінить користувача"""
    code = request.GET.get("code")
    if not code:
        return JsonResponse({"error": "Code not provided by Google"}, status=400)

    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": "http://127.0.0.1:8000/panel/google-callback/",
        "grant_type": "authorization_code",
    }
    token_response = requests.post(token_url, data=data).json()
    access_token = token_response.get("access_token")

    if not access_token:
        return JsonResponse({"error": "Failed to get access token"}, status=400)

    user_info_url = "https://www.googleapis.com/oauth2/v3/userinfo"
    user_info = requests.get(user_info_url, headers={"Authorization": f"Bearer {access_token}"}).json()

    email = user_info.get("email")
    first_name = user_info.get("given_name", "")
    last_name = user_info.get("family_name", "")

    if not email:
        return JsonResponse({"error": "Email not provided by Google"}, status=400)


    user, created = User.objects.get_or_create(
        username=email,
        defaults={
            "email": email,
            "first_name": first_name,
            "last_name": last_name
        }
    )

    if not user.is_active:
        return HttpResponseForbidden(
            "<h1>Помилка доступу</h1><p>Ваш акаунт заблоковано адміністрацією за порушення правил.</p>"
        )

    login(request, user)
    return redirect("profile")


def telegram_callback(request):

    data = request.GET.dict()
    tg_hash = data.pop('hash', None)

    if not tg_hash:
        print("ПОМИЛКА: Хеш не знайдено в запиті!")
        return JsonResponse({"error": "No hash provided"}, status=400)

    auth_date = int(data.get('auth_date', 0))
    if time.time() - auth_date > 86400:
        print("ПОМИЛКА: Данные устарели!")
        return JsonResponse({"error": "Data is outdated"}, status=400)

    data_check_string = '\n'.join([f"{k}={v}" for k, v in sorted(data.items())])
    secret_key = hashlib.sha256(settings.TELEGRAM_BOT_TOKEN.encode()).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if calculated_hash != tg_hash:
        print("Помилка, хеши не зівпали")

    tg_id = data.get('id')
    username = data.get('username') or f"tg_{tg_id}"
    first_name = data.get('first_name', '')
    last_name = data.get('last_name', '')
    email = f"{username}@telegram.com"

    try:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name
            }
        )
        print(f" Користувач: {user.username} | Створенний: {created}")

        if not user.is_active:
            html_banned_script = """
                <script>
                    alert("Ваш акаунт заблоковано адміністрацією за порушення правил.");
                    if (window.opener) {
                        window.opener.location.href = '/login/';
                    }
                    window.close();
                </script>
                """
            return HttpResponse(html_banned_script)

        user.backend = 'django.contrib.auth.backends.ModelBackend'
        login(request, user)
        print(" Сессия Django успешно создана!")

    except Exception as e:
        print(f"ОШИБКА РАБОТЫ С БАЗОЙ ИЛИ СЕССИЕЙ: {e}")
        return JsonResponse({"error": str(e)}, status=500)

    html_script = """
        <script>
            if (window.opener) {
                window.opener.location.href = '/profile/';
            } else {
                window.parent.location.href = '/profile/';
            }
            window.close();
        </script>
        """
    return HttpResponse(html_script)

def car_search_view(request):

    transport_type = request.GET.get('transport_type') or request.GET.get('transport') or None
    body_type = request.GET.get('body_type') or None
    brand = request.GET.get('brand') or None
    model = request.GET.get('model') or None

    year_min = request.GET.get('year_min') or request.GET.get('year_from') or None
    year_max = request.GET.get('year_max') or request.GET.get('year_to') or None

    price_min = request.GET.get('price_min') or None
    price_max = request.GET.get('price_max') or None

    selected_regions = request.GET.getlist('region[]') or request.GET.getlist('region')
    selected_fuels = request.GET.getlist('fuel[]') or request.GET.getlist('fuel')
    selected_transmissions = request.GET.getlist('transmission[]') or request.GET.getlist('transmission')

    sort_by = request.GET.get('sort') or 'regular'

    brand_model_label = "Марка, Модель"
    brand_name_display = ""
    model_name_display = ""

    if brand and str(brand).isdigit():
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM cars_brand WHERE id = %s LIMIT 1;", [int(brand)])
            row = cursor.fetchone()
            if row:
                brand_name_display = row[0]

    if model and str(model).isdigit():
        with connection.cursor() as cursor:
            cursor.execute("SELECT name FROM cars_carmodel WHERE id = %s LIMIT 1;", [int(model)])
            row = cursor.fetchone()
            if row:
                model_name_display = row[0]

    if brand_name_display:
        brand_model_label = f"{brand_name_display} {model_name_display}".strip()

    regions_label = "Регіон"
    if selected_regions:
        with connection.cursor() as cursor:
            str_regions = [str(r) for r in selected_regions if r]
            if str_regions:
                format_strings = ','.join(['%s'] * len(str_regions))
                cursor.execute(f"SELECT name FROM cars_region WHERE id::text IN ({format_strings});", str_regions)
                fetched_names = [r[0] for r in cursor.fetchall()]
                if fetched_names:
                    if len(fetched_names) <= 2:
                        regions_label = ", ".join(fetched_names)
                    else:
                        regions_label = f"Обрано {len(fetched_names)}"

    fuels_label = ", ".join(selected_fuels) if selected_fuels else "Пальне"
    transmissions_label = ", ".join(selected_transmissions) if selected_transmissions else "Коробка передач"

    price_label = "Вартість"
    if price_min or price_max:
        price_label = f"Від {price_min or 0} до {price_max or '...'}"

    year_label = "Рік випуску"
    if year_min or year_max:
        year_label = f"{year_min or '...'} - {year_max or '...'}"

    sql = """
        SELECT 
            c.id,
            cb.name  AS brand,
            cm.name  AS model,
            c.year_produced AS year_produced,
            c.price,
            c.mileage,
            c.body_type,
            c.transport_type,
            c.city,
            c.region,
            c.description,
            (SELECT image_url FROM car_images
             WHERE car_id = c.id
             ORDER BY is_main DESC, id ASC LIMIT 1) AS main_image_url
        FROM cars c
        LEFT JOIN cars_brand    cb ON cb.id::text = c.brand
        LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
        WHERE 1=1
    """
    params = []

    if transport_type is not None:
        sql += " AND c.transport_type = %s"
        params.append(transport_type)

    if body_type is not None:
        sql += " AND c.body_type = %s"
        params.append(body_type)

    if brand is not None:
        if str(brand).isdigit():
            sql += " AND cb.id = %s"
            params.append(int(brand))
        else:
            sql += " AND cb.name = %s"
            params.append(brand)

    if model is not None:
        if str(model).isdigit():
            sql += " AND cm.id = %s"
            params.append(int(model))
        else:
            sql += " AND cm.name = %s"
            params.append(model)

    if year_min is not None:
        sql += " AND c.year_produced >= %s"
        params.append(int(year_min))
    if year_max is not None:
        sql += " AND c.year_produced <= %s"
        params.append(int(year_max))

    if price_min is not None:
        sql += " AND c.price >= %s"
        params.append(float(price_min))
    if price_max is not None:
        sql += " AND c.price <= %s"
        params.append(float(price_max))

    if selected_regions:
        str_regions = [str(r) for r in selected_regions if r]
        if str_regions:
            format_strings = ','.join(['%s'] * len(str_regions))
            sql += f" AND c.region IN ({format_strings})"
            params.extend(str_regions)

    if sort_by == 'price_asc':
        sql += " ORDER BY c.price ASC, c.id DESC"
    elif sort_by == 'price_desc':
        sql += " ORDER BY c.price DESC, c.id DESC"
    elif sort_by == 'year_asc':
        sql += " ORDER BY c.year_produced ASC, c.id DESC"
    elif sort_by == 'year_desc':
        sql += " ORDER BY c.year_produced DESC, c.id DESC"
    elif sort_by == 'mileage_asc':
        sql += " ORDER BY c.mileage ASC, c.id DESC"
    elif sort_by == 'mileage_desc':
        sql += " ORDER BY c.mileage DESC, c.id DESC"
    elif sort_by == 'date_desc':
        sql += " ORDER BY c.id DESC"
    else:
        sql += " ORDER BY c.id DESC"

    cars_list = []
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        for row in cursor.fetchall():
            car_dict = dict(zip(columns, row))
            cars_list.append(car_dict)

    context = {
        'cars': cars_list,
        'current_sort': sort_by,

        'brands': Brand.objects.all().order_by('name'),
        'regions': Region.objects.all().order_by('name'),

        'brand_model_label': brand_model_label,
        'regions_label': regions_label,
        'fuels_label': fuels_label,
        'transmissions_label': transmissions_label,
        'price_label': price_label,
        'year_label': year_label,

        'saved_filters': {
            'transport_type': transport_type,
            'body_type': body_type,
            'brand': brand,
            'model': model,
            'year_min': year_min,
            'year_max': year_max,
            'price_min': price_min,
            'price_max': price_max,
            'regions': [str(r) for r in selected_regions],
            'fuels': selected_fuels,
            'transmissions': selected_transmissions,
        }
    }

    return render(request, 'cars/search.html', context)