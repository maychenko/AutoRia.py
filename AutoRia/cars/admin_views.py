from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
from django.db import connection
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST


def is_staff_user(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@user_passes_test(is_staff_user, login_url='login')
def admin_dashboard(request):
    user = request.user
    is_support = (user.username == 'support_safety' or user.email == 'safety@autoria.com')

    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM cars")
        total_cars = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM auth_user")
        total_users = cursor.fetchone()[0]

        start_time = connection.queries[-1]['time'] if connection.queries else 0

        cursor.execute("""
            SELECT c.id, cb.name AS brand_name, cm.name AS model_name, c.price, u.username AS creator_name
            FROM cars c
            LEFT JOIN cars_brand cb ON cb.id::text = c.brand
            LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
            LEFT JOIN auth_user u ON u.id = c.user_id
            ORDER BY c.id DESC LIMIT 5
        """)
        columns = [col[0] for col in cursor.description]
        recent_cars = [dict(zip(columns, row)) for row in cursor.fetchall()]

    context = {
        'total_cars': total_cars,
        'total_users': total_users,
        'db_latency': start_time,
        'recent_cars': recent_cars,
        'is_support': is_support,
    }
    return render(request, 'cars/admin/dashboard.html', context)


@user_passes_test(is_staff_user, login_url='login')
def admin_management(request):
    """Розподіл доступу до таблиць залежно від конкретної ролі"""
    user = request.user
    is_support = (user.username == 'support_safety' or user.email == 'safety@autoria.com')

    current_tab = request.GET.get('tab')

    if not current_tab:
        if is_support:
            current_tab = 'users'
        else:
            current_tab = 'cars'

    if current_tab == 'users':
        if not user.is_superuser and not is_support:
            return HttpResponseForbidden(
                "Помилка доступу: Модераторам заборонено перегляд інфраструктури користувачів.")

    elif current_tab == 'cars':
        if is_support and not user.is_superuser:
            return HttpResponseForbidden("Помилка доступу: Службі безпеки заборонено доступ до реєстру оголошень.")

    data_list = []
    with connection.cursor() as cursor:
        if current_tab == 'users':
            cursor.execute("""
                SELECT id, username, email, is_active, is_staff, is_superuser 
                FROM auth_user 
                ORDER BY id ASC
            """)
            columns = [col[0] for col in cursor.description]
            data_list = [dict(zip(columns, row)) for row in cursor.fetchall()]

        elif current_tab == 'cars':
            cursor.execute("""
                SELECT c.id, cb.name AS brand_name, cm.name AS model_name, c.price, c.seller_phone, u.username AS creator_name
                FROM cars c
                LEFT JOIN cars_brand cb ON cb.id::text = c.brand
                LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
                LEFT JOIN auth_user u ON u.id = c.user_id
                ORDER BY c.id DESC
            """)
            columns = [col[0] for col in cursor.description]
            data_list = [dict(zip(columns, row)) for row in cursor.fetchall()]

    context = {
        'current_tab': current_tab,
        'data_list': data_list,
        'is_support': is_support,
    }
    return render(request, 'cars/admin/management.html', context)


@user_passes_test(is_staff_user, login_url='login')
@require_POST
def delete_car_action(request, car_id):
    """Швидке видалення оголошення з репозиторію"""
    user = request.user
    if (user.username == 'support_safety' or user.email == 'safety@autoria.com') and not user.is_superuser:
        return HttpResponseForbidden("Дія заборонена для вашої ролі.")

    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM cars WHERE id = %s", [car_id])

    return redirect(request.META.get('HTTP_REFERER', 'admin_management'))


@user_passes_test(is_staff_user, login_url='login')
@require_POST
def toggle_user_active(request, user_id):
    """Бан / Розбан користувача (перемикання інфраструктури)"""
    user = request.user
    is_support = (user.username == 'support_safety' or user.email == 'safety@autoria.com')
    if not user.is_superuser and not is_support:
        return HttpResponseForbidden("Дія заборонена для вашої ролі.")

    with connection.cursor() as cursor:
        cursor.execute("SELECT is_active FROM auth_user WHERE id = %s", [user_id])
        current_status = cursor.fetchone()[0]
        cursor.execute("UPDATE auth_user SET is_active = %s WHERE id = %s", [not current_status, user_id])

    return redirect(request.META.get('HTTP_REFERER', 'admin_management') + '?tab=users')


@user_passes_test(is_staff_user, login_url='login')
@require_POST
def toggle_user_staff(request, user_id):
    """Підвищення до Staff / Зниження прав. Тільки для ROOT (Superuser)"""
    if not request.user.is_superuser:
        return HttpResponseForbidden("Тільки Головний Адмін (ROOT) може змінювати ролі персоналу.")

    with connection.cursor() as cursor:
        cursor.execute("SELECT is_staff FROM auth_user WHERE id = %s", [user_id])
        current_staff = cursor.fetchone()[0]
        cursor.execute("UPDATE auth_user SET is_staff = %s WHERE id = %s", [not current_staff, user_id])

    return redirect(request.META.get('HTTP_REFERER', 'admin_management') + '?tab=users')


@user_passes_test(is_staff_user, login_url='login')
def edit_car(request, car_id):
    user = request.user
    is_support = (user.username == 'support_safety' or user.email == 'safety@autoria.com')

    if is_support and not user.is_superuser:
        return HttpResponseForbidden("Помилка доступу.")

    with connection.cursor() as cursor:
        if request.method == 'POST':
            if 'delete_action' in request.POST:
                cursor.execute("DELETE FROM cars WHERE id = %s", [car_id])
                return redirect('admin_management')

            transport_type = request.POST.get('transport_type') or "1"
            brand = request.POST.get('brand') or "1"
            model = request.POST.get('model') or "1"
            year_produced = request.POST.get('year_produced') or None
            mileage = request.POST.get('mileage') or 0
            body_type = request.POST.get('body_type') or ""

            region = request.POST.get('region') or "1"
            city = request.POST.get('city') or "1"
            seller_phone = request.POST.get('seller_phone') or ""
            is_owner = request.POST.get('is_owner') == 'on'

            accident_history = request.POST.get('accident_history') or ""
            paint_condition = request.POST.get('paint_condition') or ""
            technical_condition = request.POST.get('technical_condition') or ""

            opt_conditioner = request.POST.get('opt_conditioner') == 'on'
            opt_window_lifters = request.POST.get('opt_window_lifters') == 'on'
            opt_power_steering = request.POST.get('opt_power_steering') == 'on'
            opt_headlights = request.POST.get('opt_headlights') == 'on'

            price = request.POST.get('price') or 0
            currency = request.POST.get('currency') or "USD"
            price_not_cleared = request.POST.get('price_not_cleared') == 'on'
            price_bargain = request.POST.get('price_bargain') == 'on'

            cursor.execute("""
                UPDATE cars 
                SET transport_type = %s, brand = %s, model = %s, year_produced = %s, 
                    mileage = %s, body_type = %s, region = %s, city = %s, 
                    seller_phone = %s, is_owner = %s, accident_history = %s, 
                    paint_condition = %s, technical_condition = %s, opt_conditioner = %s, 
                    opt_window_lifters = %s, opt_power_steering = %s, opt_headlights = %s, 
                    price = %s, currency = %s, price_not_cleared = %s, price_bargain = %s
                WHERE id = %s
            """, [
                transport_type, brand, model, year_produced, mileage, body_type,
                region, city, seller_phone, is_owner, accident_history, paint_condition,
                technical_condition, opt_conditioner, opt_window_lifters, opt_power_steering,
                opt_headlights, price, currency, price_not_cleared, price_bargain, car_id
            ])
            return redirect('admin_management')

        cursor.execute("SELECT * FROM cars WHERE id = %s", [car_id])
        columns = [col[0] for col in cursor.description]
        car_row = cursor.fetchone()

        car_data = {}
        if car_row:
            raw_data = dict(zip(columns, car_row))
            for k, v in raw_data.items():
                car_data[k] = v
                if not k.endswith('_id'):
                    car_data[f"{k}_id"] = v
                else:
                    car_data[k[:-3]] = v

        cursor.execute("SELECT id, name FROM cars_transporttype")
        transport_types = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()]

        cursor.execute("SELECT id, name FROM cars_brand")
        brands = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()]

        cursor.execute("SELECT id, name FROM cars_carmodel")
        models = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()]

        cursor.execute("SELECT id, name FROM cars_region")
        regions = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()]

        cursor.execute("SELECT id, name FROM cars_city")
        cities = [{'id': r[0], 'name': r[1]} for r in cursor.fetchall()]

    context = {
        'car': car_data,
        'transport_types': transport_types,
        'brands': brands,
        'models': models,
        'regions': regions,
        'cities': cities,
    }
    return render(request, 'cars/admin/edit_car.html', context)


@user_passes_test(is_staff_user, login_url='login')
def edit_user(request, user_id):
    """Повне керування користувачем"""
    user = request.user
    is_support = (user.username == 'support_safety' or user.email == 'safety@autoria.com')

    if not user.is_superuser and not is_support:
        return HttpResponseForbidden("Помилка доступу.")

    with connection.cursor() as cursor:
        if request.method == 'POST':
            if 'block_user_action' in request.POST:
                if not user.is_superuser:
                    return HttpResponseForbidden("Тільки адмін може блокувати користувачів.")

                cursor.execute("""
                            UPDATE auth_user 
                            SET is_active = false 
                            WHERE id = %s
                        """, [user_id])

                return redirect('/panel/management/?tab=users')

            username = request.POST.get('username')
            email = request.POST.get('email')
            first_name = request.POST.get('first_name') or ""
            last_name = request.POST.get('last_name') or ""
            is_active = request.POST.get('is_active') == 'on'
            is_staff = request.POST.get('is_staff') == 'on'

            cursor.execute("""
                UPDATE auth_user 
                SET username = %s, email = %s, first_name = %s, last_name = %s, 
                    is_active = %s, is_staff = %s
                WHERE id = %s
            """, [username, email, first_name, last_name, is_active, is_staff, user_id])
            return redirect('/panel/management/?tab=users')

        cursor.execute("SELECT * FROM auth_user WHERE id = %s", [user_id])
        columns = [col[0] for col in cursor.description]
        user_row = cursor.fetchone()
        user_data = dict(zip(columns, user_row)) if user_row else {}

    return render(request, 'cars/admin/edit_user.html', {'usr': user_data})