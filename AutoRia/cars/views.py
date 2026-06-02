from django.shortcuts import render

def holovna_storinka(request):
    shablon_avto = {
        'zagolovok': 'Audi A6 2018',
        'cina_usd': '24 500',
        'cina_uah': '980 000',
        'probih': '150 тис. км',
        'misto': 'Київ',
        'palivo': 'Дизель, 2.0 л',
        'korobka': 'Автомат',
        'foto': 'https://via.placeholder.com/350x200?text=Audi+A6'
    }

    spysok_avto = [shablon_avto, shablon_avto, shablon_avto, shablon_avto]

    kontekst = {
        'avtomobili': spysok_avto
    }

    return render(request, 'holovna.html', kontekst)