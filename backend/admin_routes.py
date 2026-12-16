
# ==========================================
# HOMEKART - ADMIN BACKEND API
# ==========================================

from flask import (
    Blueprint,
    jsonify,
    request,
    session
)

from functools import wraps
from pathlib import Path
from dotenv import load_dotenv

import os
import mysql.connector


load_dotenv(
    Path(__file__).with_name(".env")
)


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/api/admin"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def admin_db():

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3307")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database="homekart",
        charset="utf8mb4"
    )


# ==========================================
# DATABASE QUERY HELPER
# ==========================================

def query(sql, params=(), fetch=True):

    connection = admin_db()

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(sql, params)

        if fetch:

            return cursor.fetchall()

        connection.commit()

        return cursor.rowcount

    except Exception:

        connection.rollback()

        raise

    finally:

        cursor.close()

        connection.close()


# ==========================================
# ADMIN AUTHENTICATION
# ==========================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        user_id = session.get("uid")

        if not user_id:

            return jsonify({
                "error": "Login required"
            }), 401

        users = query(
            """
            SELECT user_id, role
            FROM users
            WHERE user_id = %s
            """,
            (user_id,)
        )

        if not users or users[0]["role"] != "admin":

            return jsonify({
                "error": "Administrator access required"
            }), 403

        return function(*args, **kwargs)

    return wrapper


# ==========================================
# ADMIN PROFILE
# ==========================================

@admin_bp.get("/profile")
@admin_required
def admin_profile():

    users = query(
        """
        SELECT
            user_id,
            full_name,
            email,
            phone,
            role
        FROM users
        WHERE user_id = %s
        """,
        (session["uid"],)
    )

    return jsonify(users[0])


# ==========================================
# ADMIN DASHBOARD STATISTICS
# ==========================================

@admin_bp.get("/dashboard")
@admin_required
def admin_dashboard():

    statistics = query(
        """
        SELECT

        (SELECT COUNT(*)
         FROM users
         WHERE role = 'customer')
         AS total_customers,

        (SELECT COUNT(*)
         FROM users
         WHERE role = 'seller')
         AS total_sellers,

        (SELECT COUNT(*)
         FROM businesses)
         AS total_businesses,

        (SELECT COUNT(*)
         FROM businesses
         WHERE is_active = 1)
         AS active_businesses,

        (SELECT COUNT(*)
         FROM products)
         AS total_products,

        (SELECT COUNT(*)
         FROM orders)
         AS total_orders,

        (SELECT COUNT(*)
         FROM orders
         WHERE payment_status = 'Pending')
         AS pending_payments,

        (SELECT COALESCE(SUM(total_amount), 0)
         FROM orders
         WHERE payment_status = 'Paid'
         AND order_status <> 'Cancelled')
         AS paid_revenue,

        (SELECT COALESCE(SUM(total_amount), 0)
         FROM orders
         WHERE payment_method = 'Cash on Delivery'
         AND payment_status = 'Pending'
         AND order_status <> 'Cancelled')
         AS pending_cod_value
        """
    )

    return jsonify(statistics[0])


# ==========================================
# CUSTOMER MANAGEMENT
# ==========================================

@admin_bp.get("/customers")
@admin_required
def admin_customers():

    customers = query(
        """
        SELECT
            user_id,
            full_name,
            email,
            phone,
            created_at
        FROM users
        WHERE role = 'customer'
        ORDER BY user_id DESC
        """
    )

    return jsonify(customers)


# ==========================================
# SELLER MANAGEMENT
# ==========================================

@admin_bp.get("/sellers")
@admin_required
def admin_sellers():

    sellers = query(
        """
        SELECT
            b.business_id,
            b.brand_name,
            b.description,
            b.is_active,
            u.user_id,
            u.full_name,
            u.email,
            u.phone
        FROM businesses b
        JOIN users u
            ON b.user_id = u.user_id
        ORDER BY b.business_id DESC
        """
    )

    return jsonify(sellers)


# ==========================================
# ACTIVATE OR DEACTIVATE BUSINESS
# ==========================================

@admin_bp.patch("/sellers/<int:business_id>")
@admin_required
def update_seller(business_id):

    data = request.get_json(silent=True) or {}

    active = data.get("is_active")

    if type(active) not in (bool, int) or active not in (0, 1):

        return jsonify({
            "error": "is_active must be 0 or 1"
        }), 400

    existing = query(
        """
        SELECT business_id
        FROM businesses
        WHERE business_id = %s
        """,
        (business_id,)
    )

    if not existing:

        return jsonify({
            "error": "Business not found"
        }), 404

    query(
        """
        UPDATE businesses
        SET is_active = %s
        WHERE business_id = %s
        """,
        (int(active), business_id),
        fetch=False
    )

    return jsonify({
        "ok": True,
        "message": "Business status updated"
    })


# ==========================================
# PRODUCT MANAGEMENT
# ==========================================

@admin_bp.get("/products")
@admin_required
def admin_products():

    products = query(
        """
        SELECT
            p.product_id,
            p.product_name,
            p.price,
            p.stock_quantity,
            p.is_available,
            b.brand_name,
            c.category_name

        FROM products p

        JOIN businesses b
            ON p.business_id = b.business_id

        JOIN subcategories s
            ON p.subcategory_id = s.subcategory_id

        JOIN categories c
            ON s.category_id = c.category_id

        ORDER BY p.product_id DESC
        """
    )

    return jsonify(products)


# ==========================================
# ENABLE OR DISABLE PRODUCT
# ==========================================

@admin_bp.patch("/products/<int:product_id>")
@admin_required
def update_product(product_id):

    data = request.get_json(silent=True) or {}

    available = data.get("is_available")

    if type(available) not in (bool, int) or available not in (0, 1):

        return jsonify({
            "error": "is_available must be 0 or 1"
        }), 400

    existing = query(
        """
        SELECT product_id
        FROM products
        WHERE product_id = %s
        """,
        (product_id,)
    )

    if not existing:

        return jsonify({
            "error": "Product not found"
        }), 404

    query(
        """
        UPDATE products
        SET is_available = %s
        WHERE product_id = %s
        """,
        (int(available), product_id),
        fetch=False
    )

    return jsonify({
        "ok": True,
        "message": "Product status updated"
    })


# ==========================================
# ORDER MANAGEMENT
# ==========================================

@admin_bp.get("/orders")
@admin_required
def admin_orders():

    orders = query(
        """
        SELECT
            o.order_id,
            o.user_id,
            u.full_name,
            u.phone,
            o.total_amount,
            o.order_status,
            o.payment_method,
            o.payment_status,
            o.order_date

        FROM orders o

        JOIN users u
            ON o.user_id = u.user_id

        ORDER BY o.order_id DESC
        """
    )

    return jsonify(orders)


# ==========================================
# PAYMENT MANAGEMENT
# ==========================================

@admin_bp.get("/payments")
@admin_required
def admin_payments():

    payments = query(
        """
        SELECT
            o.order_id,
            u.full_name,
            o.total_amount,
            o.payment_method,
            o.payment_status,
            o.order_status,
            o.order_date

        FROM orders o

        JOIN users u
            ON o.user_id = u.user_id

        ORDER BY o.order_id DESC
        """
    )

    return jsonify(payments)


# ==========================================
# DEMO PAYMENT HISTORY
# ==========================================

@admin_bp.get("/demo-payments")
@admin_required
def admin_demo_payments():

    payments = query(
        """
        SELECT
            demo_payment_id,
            user_id,
            reference,
            payment_method,
            amount,
            outcome,
            created_at
        FROM demo_payments
        ORDER BY demo_payment_id DESC
        """
    )

    return jsonify(payments)


# ==========================================
# CATEGORY MANAGEMENT - VIEW
# ==========================================

@admin_bp.get("/categories")
@admin_required
def admin_categories():

    categories = query(
        """
        SELECT
            c.category_id,
            c.category_name,
            s.subcategory_id,
            s.subcategory_name

        FROM categories c

        LEFT JOIN subcategories s
            ON c.category_id = s.category_id

        ORDER BY
            c.category_name,
            s.subcategory_name
        """
    )

    return jsonify(categories)


# ==========================================
# DATABASE ERROR HANDLING
# ==========================================

@admin_bp.errorhandler(mysql.connector.Error)
def handle_database_error(error):

    return jsonify({
        "error": "Database operation failed"
    }), 500


# ==========================================
# END OF HOMEKART ADMIN BACKEND
# ==========================================


# ==========================================
# ADMIN ORDER STATUS MANAGEMENT
# ==========================================

import re


# GET SUPPORTED ORDER STATUSES

@admin_bp.get("/order-statuses")
@admin_required
def get_order_statuses():

    rows = query(
        """
        SHOW COLUMNS FROM orders
        WHERE Field = 'order_status'
        """
    )

    if not rows:

        return jsonify({
            "error": "Order status column not found"
        }), 500

    column_type = rows[0]["Type"]

    statuses = re.findall(
        r"'([^']*)'",
        column_type
    )

    return jsonify({
        "statuses": statuses
    })


# ==========================================
# UPDATE CUSTOMER ORDER STATUS
# ==========================================

@admin_bp.patch("/orders/<int:order_id>/status")
@admin_required
def update_order_status(order_id):

    data = request.get_json(silent=True) or {}

    new_status = data.get("order_status")

    if not isinstance(new_status, str):

        return jsonify({
            "error": "Order status is required"
        }), 400

    new_status = new_status.strip()

    connection = admin_db()

    cursor = connection.cursor(dictionary=True)

    try:

        # CHECK DATABASE SUPPORTED STATUSES

        cursor.execute(
            """
            SHOW COLUMNS FROM orders
            WHERE Field = 'order_status'
            """
        )

        column = cursor.fetchone()

        if not column:

            return jsonify({
                "error": "Order status column not found"
            }), 500

        supported_statuses = re.findall(
            r"'([^']*)'",
            column["Type"]
        )

        if new_status not in supported_statuses:

            return jsonify({
                "error": "Unsupported order status",
                "supported_statuses": supported_statuses
            }), 400

        # LOCK CURRENT ORDER

        cursor.execute(
            """
            SELECT
                order_id,
                order_status,
                payment_status,
                payment_method
            FROM orders
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,)
        )

        order = cursor.fetchone()

        if not order:

            return jsonify({
                "error": "Order not found"
            }), 404

        current_status = order["order_status"]

        # PREVENT DUPLICATE UPDATES

        if current_status == new_status:

            return jsonify({
                "ok": True,
                "message": "Order already has this status",
                "order_status": current_status
            })

        # DEFINE NORMAL ORDER LIFECYCLE

        lifecycle = [
            "Pending",
            "Confirmed",
            "Preparing",
            "Processing",
            "Packed",
            "Shipped",
            "Out for Delivery",
            "Delivered"
        ]

        lifecycle = [
            status
            for status in lifecycle
            if status in supported_statuses
        ]

        # PREVENT CHANGES TO COMPLETED ORDERS

        if current_status in (
            "Delivered",
            "Cancelled",
            "Completed"
        ):

            return jsonify({
                "error": "Finalized order cannot be modified"
            }), 409

        # CANCELLATION REQUIRES SEPARATE HANDLING

        if new_status == "Cancelled":

            return jsonify({
                "error": "Use the cancellation workflow"
            }), 400

        # VALIDATE ORDER TRANSITION

        if current_status not in lifecycle:

            return jsonify({
                "error": "Unsupported current order status"
            }), 409

        current_index = lifecycle.index(
            current_status
        )

        allowed_statuses = lifecycle[
            current_index + 1:
            current_index + 2
        ]

        if new_status not in allowed_statuses:

            return jsonify({
                "error": "Invalid order status transition",
                "current_status": current_status,
                "allowed_statuses": allowed_statuses
            }), 409

        # PREVENT PROCESSING UNPAID ONLINE ORDERS

        if (
            order["payment_method"] != "Cash on Delivery"
            and order["payment_status"] != "Paid"
        ):

            return jsonify({
                "error": "Online payment is not confirmed"
            }), 409

        # UPDATE ORDER STATUS

        cursor.execute(
            """
            UPDATE orders
            SET order_status = %s
            WHERE order_id = %s
            """,
            (new_status, order_id)
        )

        connection.commit()

        return jsonify({
            "ok": True,
            "message": "Order status updated successfully",
            "order_id": order_id,
            "previous_status": current_status,
            "order_status": new_status
        })

    except mysql.connector.Error:

        connection.rollback()

        return jsonify({
            "error": "Unable to update order status"
        }), 500

    finally:

        if connection.in_transaction:

            connection.rollback()

        cursor.close()

        connection.close()


# ==========================================
# END ADMIN ORDER STATUS MANAGEMENT
# ==========================================


# ==========================================
# ADMIN COD PAYMENT CONFIRMATION
# ==========================================

@admin_bp.patch("/orders/<int:order_id>/payment")
@admin_required
def confirm_cod_payment(order_id):

    data = request.get_json(silent=True) or {}

    if data.get("confirm_received") is not True:

        return jsonify({
            "error": "Confirm that payment was received"
        }), 400

    connection = admin_db()

    cursor = connection.cursor(dictionary=True)

    try:

        # FIND CHECKOUT GROUP

        cursor.execute(
            """
            SELECT checkout_id
            FROM checkout_group_orders
            WHERE order_id = %s
            """,
            (order_id,)
        )

        group = cursor.fetchone()

        if group:

            cursor.execute(
                """
                SELECT checkout_id
                FROM checkout_groups
                WHERE checkout_id = %s
                FOR UPDATE
                """,
                (group["checkout_id"],)
            )

            cursor.fetchone()

        # GET CUSTOMER ORDER

        cursor.execute(
            """
            SELECT
                order_id,
                total_amount,
                order_status,
                payment_method,
                payment_status
            FROM orders
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,)
        )

        order = cursor.fetchone()

        if not order:

            return jsonify({
                "error": "Order not found"
            }), 404

        # VALIDATE PAYMENT METHOD

        if order["payment_method"] != "Cash on Delivery":

            return jsonify({
                "error": "Only COD payments can be confirmed manually"
            }), 400

        # CHECK DELIVERY STATUS

        if order["order_status"] != "Delivered":

            return jsonify({
                "error": "Order must be delivered first",
                "current_status": order["order_status"]
            }), 409

        # PREVENT DUPLICATE PAYMENTS

        if order["payment_status"] == "Paid":

            return jsonify({
                "ok": True,
                "message": "Payment already confirmed",
                "payment_status": "Paid"
            })

        if order["payment_status"] != "Pending":

            return jsonify({
                "error": "Payment is not pending"
            }), 409

        # UPDATE PAYMENT

        cursor.execute(
            """
            UPDATE orders
            SET payment_status = 'Paid'
            WHERE order_id = %s
            """,
            (order_id,)
        )

        # UPDATE MULTI-SELLER CHECKOUT

        if group:

            cursor.execute(
                """
                SELECT o.payment_status
                FROM checkout_group_orders cgo
                JOIN orders o
                    ON cgo.order_id = o.order_id
                WHERE cgo.checkout_id = %s
                ORDER BY o.order_id
                FOR UPDATE
                """,
                (group["checkout_id"],)
            )

            group_orders = cursor.fetchall()

            all_paid = bool(group_orders) and all(
                item["payment_status"] == "Paid"
                for item in group_orders
            )

            if all_paid:

                cursor.execute(
                    """
                    UPDATE checkout_groups
                    SET payment_status = 'Paid'
                    WHERE checkout_id = %s
                    """,
                    (group["checkout_id"],)
                )

        connection.commit()

        return jsonify({
            "ok": True,
            "message": "COD payment confirmed successfully",
            "order_id": order_id,
            "amount": str(order["total_amount"]),
            "payment_status": "Paid"
        })

    except mysql.connector.Error:

        connection.rollback()

        return jsonify({
            "error": "Payment confirmation failed"
        }), 500

    finally:

        if connection.in_transaction:

            connection.rollback()

        cursor.close()

        connection.close()


# ==========================================
# END COD PAYMENT CONFIRMATION
# ==========================================
