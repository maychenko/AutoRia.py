from django.shortcuts import render
from django.http import Http404
from .models import Region, City
from django.http import JsonResponse
from .models import TransportType, Brand, CarModel
from .models import Generation, UserProfile
import json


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

def sell_car_view(request):
    return render(request, 'cars/sell_car.html')

def sell_car_view(request):
    context = {
        'transport_types': TransportType.objects.all(),
        'regions': Region.objects.all(),
    }
    return render(request, 'cars/sell_car.html', context)


def get_brands(request):
    transport_type_id = request.GET.get('transport_type_id')
    # Берем бренды. Если в базе id склеенный, Джанго отдаст его как есть.
    brands = Brand.objects.filter(transport_type_id=transport_type_id).values('id', 'name')
    return JsonResponse(list(brands), safe=False)


def get_models(request):
    brand_id = request.GET.get('brand_id')

    if brand_id:
        try:
            clean_id = int(brand_id)
            models = CarModel.objects.filter(brand__id=clean_id).values('id', 'name', 'image_url')
            models_list = list(models)
            for m in models_list:
                if m['image_url'] is None:
                    m['image_url'] = ""

            return JsonResponse(models_list, safe=False)
        except (ValueError, TypeError, Exception):
            return JsonResponse([], safe=False)

    return JsonResponse([], safe=False)




def get_cities(request):
    region_id = request.GET.get('region_id')
    cities = City.objects.filter(region_id=region_id).values('id', 'name')
    return JsonResponse(list(cities), safe=False)


from django.shortcuts import render, redirect
from .models import UserProfile


def upload_avatar(request):
    if request.method == 'POST':
        avatar_file = request.FILES.get('avatar')

        if avatar_file:
            profile, created = UserProfile.objects.get_or_create(user=request.user)


            profile.avatar = avatar_file

            profile.save()

            return redirect('some_success_page')

    return render(request, 'upload_form.html')


def get_generations_api(request):
    model_id = request.GET.get('model_id')
    gens = Generation.objects.filter(model_id=model_id).values('id', 'name', 'years', 'image_url')
    return JsonResponse(list(gens), safe=False)
