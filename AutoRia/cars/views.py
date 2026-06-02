from django.shortcuts import render

def home_view(request):
    car_template = {
        'title': 'Audi A6 2018',
        'price_usd': '24 500',
        'price_uah': '980 000',
        'mileage': '150 тис. км',
        'city': 'Київ',
        'fuel': 'Дизель, 2.0 л',
        'transmission': 'Автомат',
        'image': 'https://via.placeholder.com/350x200?text=Audi+A6'
    }

    cars_list = [car_template, car_template, car_template, car_template]

    context = {
        'cars': cars_list
    }

    return render(request, 'holovna.html', context)