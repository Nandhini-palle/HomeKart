import os
import secrets
import hmac
import hashlib

from pathlib import Path
from decimal import Decimal
from datetime import date, timedelta
from io import BytesIO
from uuid import uuid4
from math import radians, sin, cos, sqrt, atan2, isfinite
from security import configure_security
from flask import (
    Flask,
    request,
    jsonify,
    session,
    send_from_directory
)

from dotenv import load_dotenv

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.exceptions import RequestEntityTooLarge

from PIL import Image, ImageOps

import mysql.connector
import razorpay


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

load_dotenv(Path(__file__).with_name('.env'))

app = Flask(
    __name__,
    static_folder='../frontend',
    static_url_path=''
)

app.secret_key = (
    os.getenv('SECRET_KEY')
    or secrets.token_hex(32)
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    MAX_CONTENT_LENGTH=6 * 1024 * 1024
)


# ==========================================
# IMAGE UPLOAD CONFIGURATION
# ==========================================

UPLOAD_FOLDER = (
    Path(__file__).resolve().parent.parent
    / 'frontend'
    / 'images'
)

UPLOAD_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)

Image.MAX_IMAGE_PIXELS = 16000000

MAX_IMAGE_SIZE = 5 * 1024 * 1024


# ==========================================
# MYSQL DATABASE CONNECTION
# ==========================================


def db():
    db_mode = os.getenv("DB_MODE", "local").strip().lower()

    config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3307")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "homekart"),
        "charset": "utf8mb4",
        "connection_timeout": 15
    }

    if db_mode == "cloud":
        ca_path = (
            Path(__file__).resolve().parent
            / "certs"
            / "isrgrootx1.pem"
        )

        if not ca_path.is_file():
            raise FileNotFoundError(
                "TiDB CA certificate not found."
            )

        config.update({
            "ssl_ca": str(ca_path),
            "ssl_verify_cert": True,
            "ssl_verify_identity": True
        })

    elif db_mode != "local":
        raise ValueError("Invalid DB_MODE configuration")

    return mysql.connector.connect(**config)

def q(sql, params=()):
    with db() as conn:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)

            if cursor.with_rows:
                return cursor.fetchall()

            conn.commit()
            return cursor.lastrowid

# ==========================================
# COMMON FUNCTIONS
# ==========================================

def err(message, status=400):

    return jsonify(error=message), status


def data():

    return request.get_json(silent=True) or {}


# ==========================================
# ERROR HANDLING
# ==========================================

@app.errorhandler(mysql.connector.Error)
def db_error(e):

    app.logger.error('%s', e)

    return err(
        'Database error; check terminal and configuration',
        500
    )


@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
@app.errorhandler(ArithmeticError)
def bad(e):

    return err('Invalid or missing input')


@app.errorhandler(RequestEntityTooLarge)
def too_large(e):

    return err(
        'Maximum photograph size is 5 MB',
        413
    )


# ==========================================
# REQUEST VALIDATION
# ==========================================

@app.before_request
def csrf():

    if (
        request.path == '/api/upload-image'
        and request.method == 'POST'
    ):

        if request.mimetype != 'multipart/form-data':

            return err('Image file required', 415)

        if request.headers.get(
            'X-HomeKart-Upload'
        ) != '1':

            return err('Invalid upload request', 403)

        return

    if (

        request.method in ('POST', 'PATCH', 'DELETE')

        and request.path != '/api/webhook'

        and not request.is_json

    ):

        return err('JSON required', 415)


# ==========================================
# HOME PAGE
# ==========================================

@app.get('/')
def home():

    return send_from_directory(
        app.static_folder,
        'index.html'
    )


# ==========================================
# CATEGORIES AND SUBCATEGORIES
# ==========================================

@app.get('/api/categories')
def categories():

    return jsonify(q('''

        SELECT

            c.*,

            s.subcategory_id,

            s.subcategory_name,

            s.subcategory_name_te

        FROM categories c

        JOIN subcategories s
            USING(category_id)

        ORDER BY

            c.category_name,

            s.subcategory_name

    '''))


# ==========================================
# GET ALL AVAILABLE PRODUCTS
# ==========================================

@app.get('/api/products')

def products():
    return jsonify(q('''
        SELECT
            p.*,
            b.brand_name,
            c.category_name,
            c.category_name_te,
            s.subcategory_name,
            s.subcategory_name_te,
            COALESCE(l.area, '') AS area,
            COALESCE(l.city, '') AS city,
            COALESCE(d.discount, 0) AS discount

        FROM products p

        JOIN businesses b
            ON p.business_id = b.business_id

        JOIN subcategories s
            ON p.subcategory_id = s.subcategory_id

        JOIN categories c
            ON s.category_id = c.category_id

        LEFT JOIN (
            SELECT
                business_id,
                MIN(location_id) AS min_location_id
            FROM business_locations
            GROUP BY business_id
        ) first_loc
            ON first_loc.business_id = b.business_id

        LEFT JOIN business_locations l
            ON l.location_id = first_loc.min_location_id

        LEFT JOIN (
            SELECT
                product_id,
                MAX(discount_percentage) AS discount
            FROM discounts
            WHERE is_active = 1
            AND NOW() BETWEEN start_date AND end_date
            GROUP BY product_id
        ) d
            ON d.product_id = p.product_id

        WHERE p.is_available = 1
        AND b.is_active = 1
    '''))

# ==========================================
# CUSTOMER AND SELLER REGISTRATION
# ==========================================

@app.post('/api/register')
def register():

    d = data()

    role = d.get('role')

    name = d['name'].strip()

    email = d['email'].strip().lower()

    pw = d['password']

    if (

        role not in ('seller', 'customer')

        or not name

        or '@' not in email

        or len(pw) < 8

    ):

        return err(
            'Invalid registration; password needs 8 characters'
        )

    with db() as c:

        with c.cursor() as cur:

            try:

                cur.execute('''

                    INSERT INTO users(

                        full_name,

                        email,

                        password_hash,

                        role

                    )

                    VALUES(%s, %s, %s, %s)

                ''', (

                    name,

                    email,

                    generate_password_hash(pw),

                    role

                ))

            except mysql.connector.IntegrityError:

                return err(
                    'Email already registered',
                    409
                )

            uid = cur.lastrowid

            if role == 'seller':

                cur.execute('''

                    INSERT INTO businesses(

                        user_id,

                        brand_name

                    )

                    VALUES(%s, %s)

                ''', (

                    uid,

                    d.get('brand') or name

                ))

                bid = cur.lastrowid

                cur.execute('''

                    INSERT INTO business_locations(

                        business_id,

                        area,

                        city

                    )

                    VALUES(%s, %s, %s)

                ''', (

                    bid,

                    d.get('area', ''),

                    d.get('city') or 'Hyderabad'

                ))

            c.commit()

    return jsonify(ok=True)


# ==========================================
# USER LOGIN
# ==========================================

@app.post('/api/login')
def login():

    d = data()

    rows = q(

        'SELECT * FROM users WHERE email = %s',

        (d.get('email', '').strip().lower(),)

    )

    if (

        not rows

        or not check_password_hash(

            rows[0]['password_hash'],

            d.get('password', '')

        )

    ):

        return err('Invalid login', 401)

    u = rows[0]

    session.clear()

    session.update(

        uid=u['user_id'],

        role=u['role']

    )

    return jsonify(ok=True)


# ==========================================
# USER LOGOUT
# ==========================================

@app.post('/api/logout')
def logout():

    session.clear()

    return jsonify(ok=True)


# ==========================================
# CURRENT USER SESSION
# ==========================================

@app.get('/api/me')
def me():

    return jsonify(
        role=session.get('role')
    )


# ==========================================
# PRODUCT PHOTOGRAPH UPLOAD
# ==========================================

@app.post('/api/upload-image')
def upload_image():

    if session.get('role') != 'seller':

        return err('Seller login required', 403)

    file = request.files.get('image')

    if not file or not file.filename:

        return err('Please select a photograph')

    raw = file.read(MAX_IMAGE_SIZE + 1)

    if len(raw) > MAX_IMAGE_SIZE:

        return err(
            'Maximum photograph size is 5 MB',
            413
        )

    filename = (
        f"{session['uid']}_{uuid4().hex}.jpg"
    )

    destination = UPLOAD_FOLDER / filename

    try:

        with Image.open(BytesIO(raw)) as image:

            if image.format not in (
                'JPEG', 'PNG', 'WEBP'
            ):

                return err(
                    'Only JPG, PNG and WebP are allowed'
                )

            if image.width * image.height > 16000000:

                return err(
                    'Image dimensions are too large'
                )

            image.load()

            image = ImageOps.exif_transpose(image)

            image.thumbnail((1200, 1200))

            image = image.convert('RGB')

            image.save(

                destination,

                format='JPEG',

                quality=85,

                optimize=True

            )

    except Exception:

        destination.unlink(missing_ok=True)

        app.logger.exception('Image upload failed')

        return err(
            'Invalid photograph or unable to save image'
        )

    return jsonify(

        ok=True,

        image_url=f'/images/{filename}'

    )


# ==========================================
# SELLER PRODUCT MANAGEMENT
# ==========================================

@app.route(
    '/api/seller',
    methods=['GET', 'POST']
)
def seller():

    if session.get('role') != 'seller':

        return err('Seller login required', 403)

    uid = session['uid']

    # GET SELLER PRODUCTS

    if request.method == 'GET':

        return jsonify(q('''

            SELECT p.*

            FROM products p

            JOIN businesses b
                USING(business_id)

            WHERE b.user_id = %s

        ''', (uid,)))


    # ADD NEW PRODUCT

    d = data()

    name = d['name'].strip()

    price = Decimal(str(d['price']))

    stock = int(d['stock'])

    discount = Decimal(
        str(d.get('discount', 0))
    )

    prep = int(d.get('prep', 0))

    image_url = d.get('image_url') or None

    if (

        not name

        or not price.is_finite()

        or price <= 0

        or stock < 0

        or prep < 0

        or not discount.is_finite()

        or not 0 <= discount <= 100

    ):

        return err(
            'Invalid product name, price, stock or discount'
        )


    # VALIDATE PRODUCT PHOTOGRAPH

    if image_url:

        if not isinstance(image_url, str):

            return err('Invalid photograph')

        filename = Path(image_url).name

        if (

            image_url != f'/images/{filename}'

            or not filename.startswith(f'{uid}_')

            or not filename.endswith('.jpg')

            or not (UPLOAD_FOLDER / filename).is_file()

        ):

            return err('Invalid photograph')


    # SAVE PRODUCT IN MYSQL

    with db() as c:

        with c.cursor() as cur:

            cur.execute('''

                SELECT business_id

                FROM businesses

                WHERE user_id = %s

                ORDER BY business_id

                LIMIT 1

            ''', (uid,))

            b = cur.fetchone()

            if not b:

                return err('Business missing')

            cur.execute('''

                INSERT INTO products(

                    business_id,

                    subcategory_id,

                    product_name,

                    description,

                    price,

                    stock_quantity,

                    unit,

                    preparation_days,

                    same_day_available,

                    customization_available,

                    image_url

                )

                VALUES(

                    %s, %s, %s, %s, %s,

                    %s, %s, %s, %s, %s, %s

                )

            ''', (

                b[0],

                int(d['subcategory']),

                name,

                d.get('description', ''),

                price,

                stock,

                d.get('unit') or 'item',

                prep,

                int(bool(d.get('same_day'))),

                int(bool(d.get('custom'))),

                image_url

            ))

            product_id = cur.lastrowid


            # ADD PRODUCT DISCOUNT

            if discount:

                cur.execute('''

                    INSERT INTO discounts(

                        product_id,

                        discount_percentage,

                        start_date,

                        end_date

                    )

                    VALUES(

                        %s,

                        %s,

                        NOW(),

                        DATE_ADD(NOW(), INTERVAL 30 DAY)

                    )

                ''', (

                    product_id,

                    discount

                ))

            c.commit()

    return jsonify(

        ok=True,

        product_id=product_id,

        image_url=image_url

    )


# ==========================================
# REMOVE SELLER PRODUCT
# ==========================================

@app.delete('/api/seller/<int:pid>')
def remove(pid):

    if session.get('role') != 'seller':

        return err('Seller login required', 403)

    q('''

        UPDATE products p

        JOIN businesses b
            USING(business_id)

        SET p.is_available = 0

        WHERE p.product_id = %s

        AND b.user_id = %s

    ''', (

        pid,

        session['uid']

    ))

    return jsonify(ok=True)


# ==========================================
# CUSTOMER ORDERS AND CHECKOUT
# ==========================================

@app.route(
    '/api/orders',
    methods=['GET', 'POST']
)
def orders():

    uid = session.get('uid')

    role = session.get('role')

    if not uid:

        return err('Login required', 401)


    # GET ORDER HISTORY

    if request.method == 'GET':

        sql = '''

            SELECT

                o.order_id,

                o.total_amount,

                o.order_status,

                o.payment_status,

                o.payment_method,

                p.product_name,

                i.quantity

            FROM orders o

            JOIN order_items i
                USING(order_id)

            JOIN products p
                USING(product_id)

            JOIN businesses b
                USING(business_id)

            WHERE

        '''

        sql += (

            'b.user_id'

            if role == 'seller'

            else 'o.user_id'

        )

        sql += '''

            = %s

            ORDER BY o.order_id DESC

        '''

        return jsonify(q(sql, (uid,)))


    # CREATE CUSTOMER ORDER

    if role != 'customer':

        return err('Customer login required', 403)

    d = data()

    qty = int(d['quantity'])

    method = d['method']

    day = date.fromisoformat(d['day'])

    mode = d['delivery']

    if (

        qty < 1

        or qty > 100

        or method not in (

            'Cash on Delivery',

            'UPI',

            'Card'

        )

        or mode not in (

            'Standard',

            'Scheduled',

            'Same Day',

            'Self Pickup'

        )

        or not d['address'].strip()

        or not d['city'].strip()

    ):

        return err('Invalid checkout')


    # CHECK RAZORPAY CONFIGURATION

    if method != 'Cash on Delivery':

        if not (

            os.getenv('RAZORPAY_KEY_ID')

            and os.getenv('RAZORPAY_KEY_SECRET')

        ):

            return err(
                'Configure Razorpay test keys first'
            )


    # CREATE ORDER IN DATABASE

    with db() as c:

        with c.cursor(dictionary=True) as cur:

            cur.execute('''

                SELECT p.*

                FROM products p

                JOIN businesses b
                    USING(business_id)

                WHERE product_id = %s

                AND p.is_available = 1

                AND b.is_active = 1

                FOR UPDATE

            ''', (

                int(d['product_id']),

            ))

            p = cur.fetchone()

            if not p or p['stock_quantity'] < qty:

                return err('Insufficient stock')


            # CHECK DELIVERY DATE

            if (

                day < date.today() + timedelta(

                    days=p['preparation_days']

                )

                or (

                    mode == 'Same Day'

                    and (

                        not p['same_day_available']

                        or day != date.today()

                    )

                )

                or (

                    mode == 'Scheduled'

                    and not p['scheduled_delivery']

                )

            ):

                return err('Delivery date unavailable')


            # CALCULATE PRODUCT DISCOUNT

            cur.execute('''

                SELECT

                    COALESCE(

                        MAX(discount_percentage),

                        0

                    ) AS discount

                FROM discounts

                WHERE product_id = %s

                AND is_active = 1

                AND NOW() BETWEEN

                    start_date AND end_date

            ''', (p['product_id'],))

            discount_percentage = (
                cur.fetchone()['discount']
            )

            discount = (

                p['price']

                * qty

                * discount_percentage

                / 100

            ).quantize(Decimal('.01'))

            total = (

                p['price'] * qty

                - discount

            )

            if (

                method != 'Cash on Delivery'

                and total <= 0

            ):

                return err(
                    'Use cash on delivery for zero total'
                )


            # SAVE CUSTOMER ADDRESS

            cur.execute('''

                INSERT INTO customer_addresses(

                    user_id,

                    address,

                    city

                )

                VALUES(%s, %s, %s)

            ''', (

                uid,

                d['address'],

                d['city']

            ))

            aid = cur.lastrowid


            # SAVE ORDER

            cur.execute('''

                INSERT INTO orders(

                    user_id,

                    address_id,

                    total_amount,

                    payment_method

                )

                VALUES(%s, %s, %s, %s)

            ''', (

                uid,

                aid,

                total,

                method

            ))

            oid = cur.lastrowid


            # SAVE ORDER ITEMS

            cur.execute('''

                INSERT INTO order_items(

                    order_id,

                    product_id,

                    quantity,

                    unit_price,

                    discount_amount

                )

                VALUES(%s, %s, %s, %s, %s)

            ''', (

                oid,

                p['product_id'],

                qty,

                p['price'],

                discount

            ))


            # SAVE DELIVERY SCHEDULE

            cur.execute('''

                INSERT INTO delivery_schedules(

                    order_id,

                    delivery_type,

                    delivery_date

                )

                VALUES(%s, %s, %s)

            ''', (

                oid,

                mode,

                day

            ))


            # UPDATE PRODUCT STOCK

            cur.execute('''

                UPDATE products

                SET stock_quantity = stock_quantity - %s

                WHERE product_id = %s

            ''', (

                qty,

                p['product_id']

            ))


            # CASH ON DELIVERY

            if method == 'Cash on Delivery':

                c.commit()

                return jsonify(order_id=oid)


            # RAZORPAY ONLINE PAYMENT

            try:

                g = client().order.create({

                    'amount': int(total * 100),

                    'currency': 'INR',

                    'receipt': f'hk_{oid}'

                })

            except Exception:

                c.rollback()

                app.logger.exception(
                    'Payment gateway error'
                )

                return err(
                    'Payment gateway unavailable',
                    502
                )


            # SAVE PAYMENT DETAILS

            cur.execute('''

                INSERT INTO payments(

                    order_id,

                    gateway_order_id,

                    payment_method,

                    amount

                )

                VALUES(%s, %s, %s, %s)

            ''', (

                oid,

                g['id'],

                method,

                total

            ))

            c.commit()

    return jsonify(

        order_id=oid,

        gateway_order_id=g['id'],

        amount=g['amount'],

        key=os.getenv('RAZORPAY_KEY_ID')

    )


# ==========================================
# RAZORPAY CLIENT
# ==========================================

def client():

    return razorpay.Client(

        auth=(

            os.environ['RAZORPAY_KEY_ID'],

            os.environ['RAZORPAY_KEY_SECRET']

        )

    )


# ==========================================
# PAYMENT CAPTURE VERIFICATION
# ==========================================

def capture(gid, pid):

    p = client().payment.fetch(pid)

    if (

        p['order_id'] != gid

        or p['status'] != 'captured'

        or p['currency'] != 'INR'

    ):

        return False

    with db() as c:

        with c.cursor(dictionary=True) as cur:

            cur.execute('''

                SELECT *

                FROM payments

                WHERE gateway_order_id = %s

                FOR UPDATE

            ''', (gid,))

            r = cur.fetchone()

            if not r:

                return False

            if int(r['amount'] * 100) != p['amount']:

                return False

            if r['payment_status'] == 'Paid':

                return r['gateway_payment_id'] == pid

            if r['payment_status'] not in (

                'Created',

                'Pending',

                'Authorized'

            ):

                return False

            cur.execute('''

                UPDATE payments

                SET

                    gateway_payment_id = %s,

                    payment_status = 'Paid',

                    paid_at = NOW(),

                    verified_at = NOW()

                WHERE payment_id = %s

            ''', (

                pid,

                r['payment_id']

            ))

            cur.execute('''

                UPDATE orders

                SET

                    payment_status = 'Paid',

                    order_status = 'Confirmed'

                WHERE order_id = %s

                AND order_status = 'Pending'

            ''', (r['order_id'],))

            c.commit()

            return True


# ==========================================
# VERIFY RAZORPAY PAYMENT
# ==========================================

@app.post('/api/verify')
def verify():

    d = data()

    gid = d['razorpay_order_id']

    pid = d['razorpay_payment_id']

    rows = q('''

        SELECT p.payment_id

        FROM payments p

        JOIN orders o
            USING(order_id)

        WHERE gateway_order_id = %s

        AND o.user_id = %s

    ''', (

        gid,

        session.get('uid')

    ))

    if not rows:

        return err('Payment not found', 403)

    try:

        client().utility.verify_payment_signature(d)

        ok = capture(gid, pid)

    except Exception:

        return err(
            'Payment not verified yet',
            400
        )

    if ok:

        return jsonify(ok=True)

    return err(
        'Awaiting captured payment',
        409
    )


# ==========================================
# RAZORPAY WEBHOOK
# ==========================================

@app.post('/api/webhook')
def webhook():

    secret = os.getenv(
        'RAZORPAY_WEBHOOK_SECRET'
    )

    sig = request.headers.get(
        'X-Razorpay-Signature',
        ''
    )

    if not secret:

        return err(
            'Webhook secret not configured',
            403
        )

    expected_signature = hmac.new(

        secret.encode(),

        request.get_data(),

        hashlib.sha256

    ).hexdigest()

    if not hmac.compare_digest(
        expected_signature,
        sig
    ):

        return err('Invalid signature', 403)

    d = data()

    if d.get('event') == 'payment.captured':

        p = d['payload']['payment']['entity']

        if not capture(

            p['order_id'],

            p['id']

        ):

            return err(
                'Payment not reconciled',
                409
            )

    return jsonify(ok=True)


# ==========================================
# PRODUCT CUSTOMIZATION
# ENGLISH AND TELUGU SUPPORT
# ==========================================

@app.post('/api/customize')
def customize():

    if session.get('role') != 'customer':

        return err('Customer login required', 403)

    d = data()

    note = d['note'].strip()

    if not note:

        return err(
            'Please describe your requirements'
        )

    q('''

        INSERT INTO customization_requests(

            user_id,

            product_id,

            customer_requirements,

            preferred_language,

            quantity

        )

        VALUES(%s, %s, %s, %s, %s)

    ''', (

        session['uid'],

        int(d['product_id']),

        note,

        'Telugu'

        if d.get('lang') == 'te'

        else 'English',

        1

    ))

    return jsonify(ok=True)


# ==========================================
# NEW MODULE: LOCATION-BASED SHOPPING
# HAVERSINE DISTANCE CALCULATION
# ==========================================

def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371

    dlat = radians(lat2 - lat1)

    dlon = radians(lon2 - lon1)

    a = (

        sin(dlat / 2) ** 2

        + cos(radians(lat1))

        * cos(radians(lat2))

        * sin(dlon / 2) ** 2

    )

    a = min(1, max(0, a))

    c = 2 * atan2(

        sqrt(a),

        sqrt(1 - a)

    )

    return earth_radius * c


# ==========================================
# NEARBY PRODUCTS AND BUSINESSES API
# ==========================================

@app.get('/api/nearby')
def nearby_products():

    try:

        latitude = float(
            request.args.get('lat', '')
        )

        longitude = float(
            request.args.get('lon', '')
        )

        radius = float(
            request.args.get('radius', 5)
        )

    except (ValueError, TypeError):

        return err(
            'Invalid location coordinates'
        )

    if not all(map(isfinite, (

        latitude,

        longitude,

        radius

    ))):

        return err('Invalid location values')

    if not (

        -90 <= latitude <= 90

        and -180 <= longitude <= 180

        and 0 < radius <= 100

    ):

        return err(
            'Location or radius out of range'
        )


    # GET PRODUCTS WITH BUSINESS LOCATIONS

    rows = q('''

        SELECT

            p.*,

            b.brand_name,

            c.category_name,

            c.category_name_te,

            s.subcategory_name,

            s.subcategory_name_te,

            l.area,

            l.city,

            l.latitude,

            l.longitude,

            l.delivery_radius_km,

            l.delivery_available,

            l.pickup_available,

            COALESCE(d.discount, 0) AS discount

        FROM products p

        JOIN businesses b
            USING(business_id)

        JOIN subcategories s
            USING(subcategory_id)

        JOIN categories c
            USING(category_id)

        JOIN business_locations l
            USING(business_id)

        LEFT JOIN (

            SELECT

                product_id,

                MAX(discount_percentage) AS discount

            FROM discounts

            WHERE is_active = 1

            AND NOW() BETWEEN

                start_date AND end_date

            GROUP BY product_id

        ) d USING(product_id)

        WHERE p.is_available = 1

        AND b.is_active = 1

        AND l.latitude BETWEEN -90 AND 90

        AND l.longitude BETWEEN -180 AND 180

    ''')

    results = {}


    # CALCULATE CUSTOMER TO BUSINESS DISTANCE

    for product in rows:

        seller_latitude = float(
            product.pop('latitude')
        )

        seller_longitude = float(
            product.pop('longitude')
        )

        distance = calculate_distance(

            latitude,

            longitude,

            seller_latitude,

            seller_longitude

        )

        if distance > radius:

            continue

        product['distance_km'] = round(
            distance,
            2
        )


        # CHECK DELIVERY AVAILABILITY

        product['can_deliver'] = bool(

            product['delivery_available']

            and product['delivery_radius_km']
                is not None

            and distance <= float(

                product['delivery_radius_km']

            )

        )


        # CALCULATE DISCOUNTED PRICE

        product['discounted_price'] = round(

            float(product['price'])

            * (

                1 - float(product['discount']) / 100

            ),

            2

        )

        pid = product['product_id']


        # KEEP NEAREST BUSINESS LOCATION

        if (

            pid not in results

            or distance < results[pid][0]

        ):

            results[pid] = (

                distance,

                product

            )


    # SORT PRODUCTS FROM NEAREST TO FARTHEST

    nearby = [

        product

        for _, product in sorted(

            results.values(),

            key=lambda item: item[0]

        )

    ]

    return jsonify(nearby)


# ==========================================
# SAVE SELLER BUSINESS LOCATION
# ==========================================

@app.post('/api/seller/location')
def save_seller_location():

    if session.get('role') != 'seller':

        return err(
            'Seller login required',
            403
        )

    d = data()

    try:

        latitude = float(d['latitude'])

        longitude = float(d['longitude'])

    except (ValueError, TypeError, KeyError):

        return err('Invalid coordinates')

    if not all(map(isfinite, (

        latitude,

        longitude

    ))):

        return err('Invalid coordinates')

    if not (

        -90 <= latitude <= 90

        and -180 <= longitude <= 180

    ):

        return err(
            'Coordinates out of range'
        )

    with db() as c:

        with c.cursor(dictionary=True) as cur:

            cur.execute('''

                SELECT l.location_id

                FROM business_locations l

                JOIN businesses b
                    USING(business_id)

                WHERE b.user_id = %s

                ORDER BY l.location_id

                LIMIT 2

                FOR UPDATE

            ''', (session['uid'],))

            locations = cur.fetchall()

            if len(locations) != 1:

                return err(

                    'Exactly one business location is required; contact administrator',

                    409

                )

            cur.execute('''

                UPDATE business_locations

                SET

                    latitude = %s,

                    longitude = %s

                WHERE location_id = %s

            ''', (

                latitude,

                longitude,

                locations[0]['location_id']

            ))

            c.commit()

    return jsonify(

        ok=True,

        message='Business location saved successfully'

    )

# ==========================================
# HOMEKART SHOPPING CART MODULE
# ==========================================

@app.route('/api/cart', methods=['GET', 'POST'])
def shopping_cart():

    if session.get('role') != 'customer':
        return err('Customer login required', 403)

    uid = session['uid']

    # ======================================
    # GET CUSTOMER CART
    # ======================================

    if request.method == 'GET':

        rows = q('''

            SELECT
                ct.cart_id,
                ct.product_id,
                ct.quantity,
                p.product_name,
                p.image_url,
                p.price,
                p.stock_quantity,
                p.is_available,
                b.is_active AS business_active,
                b.brand_name,
                COALESCE(d.discount, 0) AS discount

            FROM cart ct

            JOIN products p
                USING(product_id)

            JOIN businesses b
                USING(business_id)

            LEFT JOIN (

                SELECT
                    product_id,
                    MAX(discount_percentage) AS discount

                FROM discounts

                WHERE is_active = 1

                AND NOW() BETWEEN
                    start_date AND end_date

                GROUP BY product_id

            ) d USING(product_id)

            WHERE ct.user_id = %s

            ORDER BY ct.added_at DESC

        ''', (uid,))

        subtotal = Decimal('0.00')
        total_discount = Decimal('0.00')
        total_quantity = 0

        for item in rows:

            price = Decimal(str(item['price']))

            quantity = int(item['quantity'])

            discount = Decimal(
                str(item['discount'])
            )

            original_amount = price * quantity

            discount_amount = (
                original_amount * discount / 100
            ).quantize(Decimal('0.01'))

            final_amount = (
                original_amount - discount_amount
            )

            item['original_amount'] = original_amount

            item['discount_amount'] = discount_amount

            item['final_amount'] = final_amount

            item['stock_valid'] = bool(
                item['is_available']
                and item['business_active']
                and quantity <= item['stock_quantity']
            )

            subtotal += original_amount

            total_discount += discount_amount

            total_quantity += quantity

        return jsonify(

            items=rows,

            item_count=total_quantity,

            subtotal=subtotal,

            discount=total_discount,

            total=subtotal - total_discount

        )

    # ======================================
    # ADD PRODUCT TO CART
    # ======================================

    d = data()

    product_id = int(d['product_id'])

    quantity = int(d.get('quantity', 1))

    if quantity < 1 or quantity > 100:
        return err('Invalid quantity')

    with db() as c:

        with c.cursor(dictionary=True) as cur:

            cur.execute('''

                SELECT
                    p.stock_quantity,
                    p.is_available,
                    b.is_active

                FROM products p

                JOIN businesses b
                    USING(business_id)

                WHERE p.product_id = %s

                FOR UPDATE

            ''', (product_id,))

            product = cur.fetchone()

            if (
                not product
                or not product['is_available']
                or not product['is_active']
            ):
                return err('Product unavailable', 404)

            cur.execute('''

                SELECT quantity

                FROM cart

                WHERE user_id = %s

                AND product_id = %s

                FOR UPDATE

            ''', (uid, product_id))

            existing = cur.fetchone()

            current_quantity = (
                existing['quantity']
                if existing else 0
            )

            new_quantity = (
                current_quantity + quantity
            )

            if (
                new_quantity > product['stock_quantity']
                or new_quantity > 100
            ):
                return err('Insufficient stock')

            if existing:

                cur.execute('''

                    UPDATE cart

                    SET quantity = %s

                    WHERE user_id = %s

                    AND product_id = %s

                ''', (
                    new_quantity,
                    uid,
                    product_id
                ))

            else:

                cur.execute('''

                    INSERT INTO cart(
                        user_id,
                        product_id,
                        quantity
                    )

                    VALUES(%s, %s, %s)

                ''', (
                    uid,
                    product_id,
                    quantity
                ))

            c.commit()

    return jsonify(

        ok=True,

        message='Product added to cart'

    )


# ==========================================
# UPDATE CART QUANTITY
# ==========================================

@app.patch('/api/cart/<int:cart_id>')
def update_cart(cart_id):

    if session.get('role') != 'customer':
        return err('Customer login required', 403)

    d = data()

    quantity = int(d['quantity'])

    if quantity < 1 or quantity > 100:
        return err('Invalid quantity')

    with db() as c:

        with c.cursor(dictionary=True) as cur:

            cur.execute('''

                SELECT
                    ct.cart_id,
                    p.stock_quantity,
                    p.is_available,
                    b.is_active

                FROM cart ct

                JOIN products p
                    USING(product_id)

                JOIN businesses b
                    USING(business_id)

                WHERE ct.cart_id = %s

                AND ct.user_id = %s

                FOR UPDATE

            ''', (
                cart_id,
                session['uid']
            ))

            item = cur.fetchone()

            if not item:
                return err('Cart item not found', 404)

            if (
                not item['is_available']
                or not item['is_active']
            ):
                return err('Product unavailable')

            if quantity > item['stock_quantity']:
                return err('Insufficient stock')

            cur.execute('''

                UPDATE cart

                SET quantity = %s

                WHERE cart_id = %s

                AND user_id = %s

            ''', (
                quantity,
                cart_id,
                session['uid']
            ))

            c.commit()

    return jsonify(

        ok=True,

        message='Cart quantity updated'

    )


# ==========================================
# REMOVE PRODUCT FROM CART
# ==========================================

@app.delete('/api/cart/<int:cart_id>')
def remove_cart_item(cart_id):

    if session.get('role') != 'customer':
        return err('Customer login required', 403)

    q('''

        DELETE FROM cart

        WHERE cart_id = %s

        AND user_id = %s

    ''', (
        cart_id,
        session['uid']
    ))

    return jsonify(

        ok=True,

        message='Product removed from cart'

    )


# ==========================================
# CLEAR CUSTOMER CART
# ==========================================

@app.delete('/api/cart')
def clear_cart():

    if session.get('role') != 'customer':
        return err('Customer login required', 403)

    q('''

        DELETE FROM cart

        WHERE user_id = %s

    ''', (session['uid'],))

    return jsonify(

        ok=True,

        message='Cart cleared successfully'

    )


# ==========================================
# CART ITEM COUNT
# ==========================================

@app.get('/api/cart/count')
def cart_count():

    if session.get('role') != 'customer':

        return jsonify(count=0)

    rows = q('''

        SELECT
            COALESCE(SUM(quantity), 0) AS count

        FROM cart

        WHERE user_id = %s

    ''', (session['uid'],))

    return jsonify(

        count=int(rows[0]['count'])

    )

# ==========================================
# CUSTOMER DEMO PAYMENT HISTORY
# ==========================================

@app.get('/api/payment-history')
def payment_history():

    if session.get('role') != 'customer':
        return err('Customer login required', 403)

    uid = session['uid']

    with db() as connection:

        with connection.cursor(dictionary=True) as cursor:

            cursor.execute("""
                SELECT
                    demo_payment_id,
                    reference,
                    payment_method,
                    amount,
                    outcome,
                    created_at
                FROM demo_payments
                WHERE user_id = %s
                ORDER BY demo_payment_id DESC
            """, (uid,))

            payments = cursor.fetchall()

    for payment in payments:

        payment['amount'] = str(payment['amount'])

        payment['created_at'] = (
            payment['created_at'].strftime(
                '%d-%m-%Y %H:%M:%S'
            )
        )

    return jsonify(payments)


# ==========================================
# END CUSTOMER PAYMENT HISTORY
# ==========================================
# ==========================================
# START HOMEKART APPLICATION
# ==========================================

# ==========================================
# HOMEKART MULTI-SELLER CHECKOUT
# ==========================================

from decimal import Decimal
from datetime import date, timedelta
from uuid import uuid4


@app.post('/api/cart/checkout')
def checkout_cart():

    if session.get('role') != 'customer':
        return err('Customer login required', 403)

    d = data()

    uid = session['uid']

    method = d.get('method')

    demo = method in (
        'UPI Demo',
        'Card Demo'
    )

    # Validate payment method

    if method != 'Cash on Delivery' and not demo:

        return err('Unsupported cart payment method')

    # Independent demo payment configuration

    if demo and (
        os.getenv('PAYMENT_MODE') != 'demo'
        or os.getenv('HOMEKART_ENV') != 'development'
        or request.remote_addr not in (
            '127.0.0.1',
            '::1'
        )
    ):

        return err('Demo payments are disabled', 403)

    outcome = d.get('demo_outcome', 'success')

    if demo and outcome not in (
        'success',
        'failure'
    ):

        return err('Invalid demo outcome')

    # Customer delivery information

    address = str(
        d.get('address', '')
    ).strip()

    city = str(
        d.get('city', '')
    ).strip()

    mode = d.get('delivery')

    try:

        day = date.fromisoformat(
            d.get('day', '')
        )

    except (ValueError, TypeError):

        return err('Invalid delivery date')

    if not address or not city or mode not in (
        'Standard',
        'Scheduled',
        'Same Day',
        'Self Pickup'
    ):

        return err('Invalid checkout details')

    # Start database transaction

    with db() as c:

        try:

            with c.cursor(dictionary=True) as cur:

                # Lock customer checkout

                cur.execute('''

                    SELECT user_id

                    FROM users

                    WHERE user_id = %s

                    FOR UPDATE

                ''', (uid,))

                cur.fetchone()

                # Retrieve cart products

                cur.execute('''

                    SELECT

                        ct.cart_id,
                        ct.quantity,
                        p.*,
                        b.is_active AS business_active

                    FROM cart ct

                    JOIN products p
                        USING(product_id)

                    JOIN businesses b
                        USING(business_id)

                    WHERE ct.user_id = %s

                    ORDER BY p.product_id

                    FOR UPDATE

                ''', (uid,))

                items = cur.fetchall()

                if not items:

                    return err('Cart is empty', 409)

                # ==================================
                # GROUP PRODUCTS BY SELLER
                # ==================================

                groups = {}

                for p in items:

                    groups.setdefault(
                        p['business_id'],
                        []
                    ).append(p)

                # Validate seller delivery options

                flag = (
                    'pickup_available'
                    if mode == 'Self Pickup'
                    else 'delivery_available'
                )

                for business_id in sorted(groups):

                    cur.execute('''

                        SELECT

                            delivery_available,
                            pickup_available

                        FROM business_locations

                        WHERE business_id = %s

                    ''', (business_id,))

                    locations = cur.fetchall()

                    if not any(
                        location[flag]
                        for location in locations
                    ):

                        return err(
                            'Selected delivery method '
                            'unavailable for seller '
                            + str(business_id)
                        )

                # ==================================
                # VALIDATE STOCK AND DISCOUNTS
                # ==================================

                total = Decimal('0.00')

                for p in items:

                    qty = p['quantity']

                    if (
                        not p['is_available']
                        or not p['business_active']
                        or not 1 <= qty <= min(
                            100,
                            p['stock_quantity']
                        )
                    ):

                        return err(
                            'Unavailable product or '
                            'insufficient stock: '
                            + p['product_name'],
                            409
                        )

                    minimum_date = (
                        date.today()
                        + timedelta(
                            days=p['preparation_days']
                        )
                    )

                    if (
                        day < minimum_date

                        or (
                            mode == 'Same Day'
                            and (
                                not p['same_day_available']
                                or day != date.today()
                            )
                        )

                        or (
                            mode == 'Scheduled'
                            and not p['scheduled_delivery']
                        )
                    ):

                        return err(
                            'Delivery date unavailable: '
                            + p['product_name']
                        )

                    # Retrieve active discount

                    cur.execute('''

                        SELECT

                            COALESCE(
                                MAX(discount_percentage),
                                0
                            ) AS discount

                        FROM discounts

                        WHERE product_id = %s

                        AND is_active = 1

                        AND NOW() BETWEEN
                            start_date AND end_date

                    ''', (p['product_id'],))

                    discount = cur.fetchone()['discount']

                    p['line_discount'] = (

                        p['price']
                        * qty
                        * discount
                        / 100

                    ).quantize(
                        Decimal('.01')
                    )

                    total += (

                        p['price'] * qty

                        - p['line_discount']

                    )

                # ==================================
                # INDEPENDENT DEMO PAYMENT
                # NO RAZORPAY TOKENS REQUIRED
                # ==================================

                if demo:

                    reference = (
                        'DEMO_' + uuid4().hex
                    )

                    cur.execute('''

                        INSERT INTO demo_payments (

                            user_id,
                            reference,
                            payment_method,
                            amount,
                            outcome

                        )

                        VALUES (
                            %s, %s, %s, %s, %s
                        )

                    ''', (

                        uid,
                        reference,
                        method,
                        total,
                        outcome

                    ))

                    c.commit()

                    return jsonify(

                        ok=True,

                        demo=True,

                        reference=reference,

                        outcome=outcome,

                        total=total,

                        message=(
                            'Simulation only; '
                            'no money charged '
                            'or order created'
                        )

                    )

                # ==================================
                # CASH ON DELIVERY CHECKOUT
                # ==================================

                cur.execute('''

                    INSERT INTO customer_addresses (

                        user_id,
                        address,
                        city

                    )

                    VALUES (%s, %s, %s)

                ''', (

                    uid,
                    address,
                    city

                ))

                aid = cur.lastrowid

                # Generate combined checkout reference

                reference = (
                    'HK_' + uuid4().hex
                )

                # Create combined checkout

                cur.execute('''

                    INSERT INTO checkout_groups (

                        user_id,
                        checkout_reference,
                        total_amount,
                        payment_method

                    )

                    VALUES (%s, %s, %s, %s)

                ''', (

                    uid,
                    reference,
                    total,
                    method

                ))

                checkout_id = cur.lastrowid

                order_ids = []

                # ==================================
                # CREATE INDIVIDUAL SELLER ORDERS
                # ==================================

                for business_id, seller_items in sorted(
                    groups.items()
                ):

                    seller_total = sum(

                        (

                            p['price']
                            * p['quantity']
                            - p['line_discount']

                            for p in seller_items

                        ),

                        Decimal('0.00')

                    )

                    # Create seller order

                    cur.execute('''

                        INSERT INTO orders (

                            user_id,
                            address_id,
                            total_amount,
                            payment_method

                        )

                        VALUES (%s, %s, %s, %s)

                    ''', (

                        uid,
                        aid,
                        seller_total,
                        method

                    ))

                    oid = cur.lastrowid

                    order_ids.append(oid)

                    # Link order to combined checkout

                    cur.execute('''

                        INSERT INTO checkout_group_orders (

                            checkout_id,
                            order_id,
                            business_id

                        )

                        VALUES (%s, %s, %s)

                    ''', (

                        checkout_id,
                        oid,
                        business_id

                    ))

                    # ==================================
                    # INSERT INDIVIDUAL ORDER ITEMS
                    # ==================================

                    for p in seller_items:

                        cur.execute('''

                            INSERT INTO order_items (

                                order_id,
                                product_id,
                                quantity,
                                unit_price,
                                discount_amount

                            )

                            VALUES (
                                %s, %s, %s, %s, %s
                            )

                        ''', (

                            oid,
                            p['product_id'],
                            p['quantity'],
                            p['price'],
                            p['line_discount']

                        ))

                        # Update available stock

                        cur.execute('''

                            UPDATE products

                            SET stock_quantity =
                                stock_quantity - %s

                            WHERE product_id = %s

                        ''', (

                            p['quantity'],
                            p['product_id']

                        ))

                        # Remove purchased cart item

                        cur.execute('''

                            DELETE FROM cart

                            WHERE cart_id = %s

                            AND user_id = %s

                        ''', (

                            p['cart_id'],
                            uid

                        ))

                    # Create delivery schedule

                    cur.execute('''

                        INSERT INTO delivery_schedules (

                            order_id,
                            delivery_type,
                            delivery_date

                        )

                        VALUES (%s, %s, %s)

                    ''', (

                        oid,
                        mode,
                        day

                    ))

                # Save all changes

                c.commit()

                # Return checkout confirmation

                return jsonify(

                    ok=True,

                    checkout_id=checkout_id,

                    reference=reference,

                    order_ids=order_ids,

                    order_id=order_ids[0],

                    seller_count=len(groups),

                    total=total,

                    item_count=sum(
                        p['quantity']
                        for p in items
                    )

                )

        finally:

            # Roll back incomplete transactions

            if c.in_transaction:

                c.rollback()


# ==========================================
# END MULTI-SELLER CHECKOUT
# ==========================================
from admin_routes import admin_bp

app.register_blueprint(admin_bp)

# ==========================================
# ENABLE HOMEKART SECURITY
# ==========================================

# ==========================================
# ACTIVATE HOMEKART SECURITY
# ==========================================

limiter = configure_security(app)

print("Security configuration successfully loaded")

if __name__ == '__main__':

    print('====================================')
    print('HOMEKART APPLICATION STARTING')
    print('====================================')
    print('Database: homekart')
    print('MySQL Port:', os.getenv('DB_PORT', '3307'))
    print('Image Folder:', UPLOAD_FOLDER)
    print('Location Module: Enabled')
    print('Application URL: http://127.0.0.1:5000')
    print('====================================')

    app.run(

        host='127.0.0.1',

        port=5000,

        debug=False
    )



