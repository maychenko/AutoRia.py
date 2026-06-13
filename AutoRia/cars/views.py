import json
import requests
from django.db import connection
from django.http import Http404, JsonResponse
from django.shortcuts import render, redirect

from .models import (
    Brand, CarModel, City, Generation,
    Region, TransportType, UserProfile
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
        'images': '["https://cdn1.riastatic.com/photosnew/auto/photo/porsche_911__628430591fx.jpg","https://cdn2.riastatic.com/photosnew/auto/photo/porsche_911__628430592fx.jpg","https://cdn3.riastatic.com/photosnew/auto/photo/porsche_911__628430593fx.jpg","https://cdn0.riastatic.com/photosnew/auto/photo/porsche_911__628430595fx.jpg","https://cdn1.riastatic.com/photosnew/auto/photo/porsche_911__628430596fx.jpg","https://cdn2.riastatic.com/photosnew/auto/photo/porsche_911__628430597fx.jpg","https://cdn3.riastatic.com/photosnew/auto/photo/porsche_911__628430598fx.jpg","https://cdn0.riastatic.com/photosnew/auto/photo/porsche_911__628430599fx.jpg"]',
    },
    2: {
        'id': 2,
        'brand': 'Honda',
        'model': 'CR-V',
        'year': 2021,
        'price_usd': '37 900',
        'price_uah': '1 677 075',
        'mileage': '29 тис. км',
        'fuel': 'Гібрид, 1.99 л',
        'transmission': 'Варіатор',
        'city': 'Дніпро',
        'color': 'Білий',
        'vin': 'JHMRE3H50ES000001',
        'plate': 'КА 4753 НМ',
        'date': '2 дні тому',
        'photo': 'https://cdn1.riastatic.com/photosnew/auto/photo/honda_cr-v__644974066fx.jpg',
        'images': '["https://cdn1.riastatic.com/photosnew/auto/photo/honda_cr-v__644974066fx.jpg","https://cdn2.riastatic.com/photosnew/auto/photo/honda_cr-v__644974067fx.jpg","https://cdn3.riastatic.com/photosnew/auto/photo/honda_cr-v__644974068fx.jpg"]',
    },
    3: {
        'id': 3,
        'brand': 'Porsche',
        'model': 'Cayman',
        'year': 2020,
        'price_usd': '69 000',
        'price_uah': '3 053 250',
        'mileage': '17 тис. км',
        'fuel': 'Бензин, 1.99 л',
        'transmission': 'Автомат',
        'city': 'Львів',
        'color': 'Сірий',
        'vin': 'WP0ZZZ98ZLS270001',
        'plate': '',
        'date': '19 днів тому',
        'photo': 'https://cdn0.riastatic.com/photosnew/auto/photo/porsche_cayman__642845100fx.jpg',
        'images': '["https://cdn0.riastatic.com/photosnew/auto/photo/porsche_cayman__642845100fx.jpg","https://cdn1.riastatic.com/photosnew/auto/photo/porsche_cayman__642845101fx.jpg","https://cdn2.riastatic.com/photosnew/auto/photo/porsche_cayman__642845102fx.jpg"]',
    },
    4: {
        'id': 4,
        'brand': 'Honda',
        'model': 'CR-V',
        'year': 2023,
        'price_usd': '37 000',
        'price_uah': '1 637 250',
        'mileage': '84 тис. км',
        'fuel': 'Гібрид, 1.99 л',
        'transmission': 'Варіатор',
        'city': 'Київ',
        'color': 'Синій',
        'vin': 'JHMRE3H50ES000002',
        'plate': '',
        'date': '5 днів тому',
        'photo': 'https://cdn1.riastatic.com/photosnew/auto/photo/honda_cr-v__601234501fx.jpg',
        'images': '["https://cdn1.riastatic.com/photosnew/auto/photo/honda_cr-v__601234501fx.jpg","https://cdn2.riastatic.com/photosnew/auto/photo/honda_cr-v__601234502fx.jpg"]',
    },
    5: {
        'id': 5,
        'brand': 'Volvo',
        'model': 'XC60',
        'year': 2025,
        'price_usd': '66 318',
        'price_uah': '2 751 328',
        'mileage': 'Без пробігу',
        'fuel': 'Гібрид, 2 л',
        'transmission': 'Автомат',
        'city': 'Київ',
        'color': 'Чорний',
        'vin': 'YV1DZAN68P2000001',
        'plate': '',
        'date': '2 дні тому',
        'photo': 'https://cdn1.riastatic.com/photosnew/auto/photo/volvo_xc60__645001001fx.jpg',
        'images': '["https://cdn1.riastatic.com/photosnew/auto/photo/volvo_xc60__645001001fx.jpg","https://cdn2.riastatic.com/photosnew/auto/photo/volvo_xc60__645001002fx.jpg"]',
    },
    6: {
        'id': 6,
        'brand': 'Audi',
        'model': 'RS6',
        'year': 2010,
        'price_usd': '65 000',
        'price_uah': '2 876 250',
        'mileage': '55 тис. км',
        'fuel': 'Бензин, 4.99 л',
        'transmission': 'Автомат',
        'city': 'Дніпро',
        'color': 'Сірий',
        'vin': 'WAUZZZ4G0AN000001',
        'plate': 'КЕ 9999 ВС',
        'date': '23 дні тому',
        'photo': 'https://cdn2.riastatic.com/photosnew/auto/photo/audi_rs6__587204762fx.jpg',
        'images': '["https://cdn2.riastatic.com/photosnew/auto/photo/audi_rs6__587204762fx.jpg","https://cdn3.riastatic.com/photosnew/auto/photo/audi_rs6__587204763fx.jpg"]',
    },
}


def home_view(request):
    cars = []
    for c in CARS.values():
        car = dict(c)
        car['images_list'] = json.loads(car['images'])
        cars.append(car)
    return render(request, 'cars/holovna.html', {'cars': cars})


def car_detail(request, pk):
    car_data = CARS.get(pk)
    if car_data is None:
        raise Http404("Машина не знайдена")

    car = dict(car_data)
    car['images_list'] = json.loads(car['images'])

    similar_cars = []
    for c in CARS.values():
        if c['id'] != pk:
            sc = dict(c)
            sc['images_list'] = json.loads(sc['images'])
            similar_cars.append(sc)

    return render(request, 'cars/car_detail.html', {
        'car': car,
        'cars': similar_cars[:3],
    })


def login_view(request):
    return render(request, 'cars/login.html')


def profile_view(request):
    return render(request, 'cars/profile.html')


# Вспомогательная функция для Cloudflare
def upload_to_cloudflare(file_object):
    account_id = "твой_cloudflare_account_id"
    api_token = "твой_cloudflare_api_token"

    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/images/v1"
    headers = {"Authorization": f"Bearer {api_token}"}
    files = {"file": file_object}

    try:
        response = requests.post(url, headers=headers, files=files, timeout=10)
        if response.status_code == 200:
            return response.json()["result"]["variants"][0]
    except Exception as e:
        print(f"Ошибка загрузки в Cloudflare: {e}")
    return None


# ОБ'ЄДНАНА ФУНКЦІЯ: Відображення форми + Збереження оголошення
def sell_car_view(request):
    if request.method == 'POST':
        # 1. Збір основних текстових полів і селекторів
        transport_type = request.POST.get('transport_type', '')
        brand = request.POST.get('brand', '')
        model = request.POST.get('model', '')

        # Захист від порожніх рядків при приведенні до типів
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

        # 2. Додаткові селектори опцій комфорту (НАЗВИ СИНХРОНІЗОВАНІ З ТВОЇМ HTML)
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

        # 3. Ціна та чекбокси умов продажу (НАЗВИ СИНХРОНІЗОВАНІ З ТВОЇМ HTML)
        price = float(request.POST.get('price', 0)) if request.POST.get('price') else 0.0
        currency = request.POST.get('currency', '$')
        price_not_cleared = request.POST.get('not_cleared') == 'on'
        price_bargain = request.POST.get('possible_bargain') == 'on'
        price_exchange = request.POST.get('possible_exchange') == 'on'
        price_parts = request.POST.get('installment') == 'on'

        seller_phone = request.POST.get('phone', '')
        youtube_link = request.POST.get('youtube_link', '')

        # Групуємо списки чекбоксів (Мультимедіа, Безпека тощо) в один JSON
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

        # 4. Запис у базу даних Supabase
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO cars (
                    transport_type, brand, model, year_produced, mileage, body_type, region, city, vin_code, is_owner,
                    description, no_autobusiness, color, is_metallic, imported_from, accident_history, paint_condition, technical_condition,
                    opt_conditioner, opt_window_lifters, opt_interior_materials, opt_interior_color, opt_power_steering, opt_steering_adjustment,
                    opt_spare_wheel, opt_headlights, opt_seat_height_adj, opt_seat_memory, opt_seat_heating, opt_seat_ventilation,
                    features_checkboxes, price, currency, price_not_cleared, price_bargain, price_exchange, price_parts,
                    seller_phone, youtube_link
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id;
            """, [
                transport_type, brand, model, year_produced, mileage, body_type, region, city, vin_code, is_owner,
                description, no_autobusiness, color, is_metallic, imported_from, accident_history, paint_condition,
                technical_condition,
                opt_conditioner, opt_window_lifters, opt_interior_materials, opt_interior_color, opt_power_steering,
                opt_steering_adjustment,
                opt_spare_wheel, opt_headlights, opt_seat_height_adj, opt_seat_memory, opt_seat_heating,
                opt_seat_ventilation,
                json.dumps(checkboxes_data),
                price, currency, price_not_cleared, price_bargain, price_exchange, price_parts,
                seller_phone, youtube_link
            ])
            new_car_id = cursor.fetchone()[0]

        # 5. Обробка та завантаження зображень
        images = request.FILES.getlist('images')
        for index, image_file in enumerate(images):
            cloudflare_url = upload_to_cloudflare(image_file)
            if cloudflare_url:
                is_main = (index == 0)  # Перша картинка стане головною
                with connection.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO car_images (car_id, image_url, is_main)
                        VALUES (%s, %s, %s);
                    """, [new_car_id, cloudflare_url, is_main])

        return redirect('profile')

    context = {
        'transport_types': TransportType.objects.all(),
        'regions': Region.objects.all(),
        'years': range(2026, 1899, -1),
    }
    return render(request, 'cars/sell_car.html', context)




def get_brands(request):
    transport_type_id = request.GET.get('transport_type_id')
    brands = Brand.objects.filter(transport_type_id=transport_type_id).values('id', 'name')
    return JsonResponse(list(brands), safe=False)


def get_models(request):
    brand_id = request.GET.get('brand_id')
    if brand_id:
        try:
            models = CarModel.objects.filter(brand__id=int(brand_id)).values('id', 'name', 'image_url')
            models_list = list(models)
            for m in models_list:
                if m['image_url'] is None:
                    m['image_url'] = ""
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


# --- Профиль пользователя ---

def upload_avatar(request):
    if request.method == 'POST' and request.FILES.get('avatar'):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        profile.avatar = request.FILES.get('avatar')
        profile.save()
        return redirect('profile')
    return render(request, 'upload_form.html')

