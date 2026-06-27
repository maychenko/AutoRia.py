from django.db import connection

def get_user_cars(user_id, filters=None):
    cars_list = []
    sql = """
        SELECT 
            c.id, c.brand, c.model, c.city,
            cb.name  AS brand_name,
            cm.name  AS model_name,
            c.year_produced AS year,
            c.price, c.mileage,
            cc.name  AS city_name,
            u.email  AS account_email,
            (SELECT image_url FROM car_images WHERE car_id = c.id ORDER BY is_main DESC, id ASC LIMIT 1) AS photo
        FROM cars c
        LEFT JOIN cars_brand    cb ON cb.id::text = c.brand
        LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
        LEFT JOIN cars_city     cc ON cc.id::text = c.city
        LEFT JOIN auth_user     u  ON u.id = c.user_id
        WHERE c.user_id = %s
    """
    params = [user_id]

    if filters:
        if filters.get('brand'):
            sql += " AND cb.name ILIKE %s"
            params.append(f"%{filters['brand']}%")
        if filters.get('model'):
            sql += " AND cm.name ILIKE %s"
            params.append(f"%{filters['model']}%")
        if filters.get('price_from'):
            sql += " AND c.price >= %s"
            params.append(filters['price_from'])
        if filters.get('price_to'):
            sql += " AND c.price <= %s"
            params.append(filters['price_to'])

    sql += " ORDER BY c.id DESC;"

    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        for row in cursor.fetchall():
            car_dict = dict(zip(columns, row))
            car_dict['mileage'] = f"{car_dict['mileage']} тис. км" if car_dict.get('mileage') else "Без пробігу"
            car_dict['price_uah'] = int(car_dict['price']) * 45 if car_dict.get('price') else 0
            cars_list.append(car_dict)

    return cars_list


def delete_user_car(car_id, user_id):
    with connection.cursor() as cursor:
        cursor.execute("""
            DELETE FROM cars 
            WHERE id = %s AND user_id = %s;
        """, [car_id, user_id])


def get_user_cars(user_id, filters=None):
    cars_list = []
    sql = """
        SELECT 
            c.id,
            cb.name  AS brand,
            cm.name  AS model,
            cc.name  AS city,
            c.year_produced AS year,
            c.price, 
            c.mileage,
            u.email  AS account_email,
            (SELECT image_url FROM car_images WHERE car_id = c.id ORDER BY is_main DESC, id ASC LIMIT 1) AS photo
        FROM cars c
        LEFT JOIN cars_brand    cb ON cb.id::text = c.brand
        LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
        LEFT JOIN cars_city     cc ON cc.id::text = c.city
        LEFT JOIN auth_user     u  ON u.id = c.user_id
        WHERE c.user_id = %s
    """
    params = [user_id]

    if filters:
        if filters.get('brand'):
            sql += " AND cb.name ILIKE %s"
            params.append(f"%{filters['brand']}%")
        if filters.get('model'):
            sql += " AND cm.name ILIKE %s"
            params.append(f"%{filters['model']}%")
        if filters.get('price_from'):
            sql += " AND c.price >= %s"
            params.append(filters['price_from'])
        if filters.get('price_to'):
            sql += " AND c.price <= %s"
            params.append(filters['price_to'])

    sql += " ORDER BY c.id DESC;"

    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        for row in cursor.fetchall():
            car_dict = dict(zip(columns, row))
            car_dict['mileage'] = f"{car_dict['mileage']} тис. км" if car_dict.get('mileage') else "Без пробігу"
            car_dict['price_uah'] = int(car_dict['price']) * 45 if car_dict.get('price') else 0
            cars_list.append(car_dict)

    return cars_list


def delete_user_car(car_id, user_id):
    with connection.cursor() as cursor:
        cursor.execute("""
            DELETE FROM cars 
            WHERE id = %s AND user_id = %s;
        """, [car_id, user_id])


def get_user_favorites(user_id):
    favorites_list = []
    sql = """
        SELECT 
            c.id, 
            cb.name AS brand, 
            cm.name AS model, 
            c.price, 
            c.mileage, 
            cc.name AS city, 
            u.email AS account_email,
            (SELECT image_url FROM car_images WHERE car_id = c.id ORDER BY is_main DESC, id ASC LIMIT 1) AS photo,
            c.year_produced AS year
        FROM user_favorites f
        JOIN cars c ON f.car_id = c.id
        LEFT JOIN cars_brand cb ON cb.id::text = c.brand
        LEFT JOIN cars_carmodel cm ON cm.id::text = c.model
        LEFT JOIN cars_city cc ON cc.id::text = c.city
        LEFT JOIN auth_user u ON c.user_id = u.id
        WHERE f.user_id = %s
        ORDER BY f.id DESC
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [user_id])
        columns = [col[0] for col in cursor.description]
        for row in cursor.fetchall():
            car_dict = dict(zip(columns, row))

            car_dict['mileage'] = f"{car_dict['mileage']} тис. км" if car_dict.get('mileage') else "Без пробігу"
            car_dict['price_uah'] = int(car_dict['price'] * 45) if car_dict.get('price') else 0

            favorites_list.append(car_dict)

    return favorites_list


def is_favorite(user_id, car_id):
    sql = "SELECT 1 FROM user_favorites WHERE user_id = %s AND car_id = %s"
    with connection.cursor() as cursor:
        cursor.execute(sql, [user_id, car_id])
        return cursor.fetchone() is not None


def toggle_favorite(user_id, car_id):
    with connection.cursor() as cursor:
        if is_favorite(user_id, car_id):
            cursor.execute("DELETE FROM user_favorites WHERE user_id = %s AND car_id = %s", [user_id, car_id])
            return False
        else:
            cursor.execute("INSERT INTO user_favorites (user_id, car_id) VALUES (%s, %s)", [user_id, car_id])
            return True


def remove_from_favorites(user_id, car_id):
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM user_favorites WHERE user_id = %s AND car_id = %s", [user_id, car_id])
