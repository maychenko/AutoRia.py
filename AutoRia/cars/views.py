from django.shortcuts import render
from django.http import Http404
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