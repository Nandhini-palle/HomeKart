
import os
import re

from datetime import timedelta

from flask import request, jsonify

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# ==========================================
# SECURITY CONFIGURATION
# ==========================================

def configure_security(app):

    production = (
        os.getenv("HOMEKART_ENV", "development")
        .lower() == "production"
    )

    # ======================================
    # SESSION SECURITY
    # ======================================

    app.config.update(

        SESSION_COOKIE_HTTPONLY=True,

        SESSION_COOKIE_SAMESITE="Lax",

        SESSION_COOKIE_SECURE=production,

        PERMANENT_SESSION_LIFETIME=timedelta(hours=2),

        MAX_CONTENT_LENGTH=6 * 1024 * 1024

    )

    # ======================================
    # PRODUCTION SECRET KEY CHECK
    # ======================================

    if production:

        secret = os.getenv("SECRET_KEY", "")

        if len(secret) < 32:

            raise RuntimeError(
                "A strong SECRET_KEY is required."
            )

    # ======================================
    # API RATE LIMITING
    # ======================================

    storage_uri = os.getenv(
        "RATELIMIT_STORAGE_URI",
        "memory://"
    )

    if production and storage_uri == "memory://":

        raise RuntimeError(
            "Configure shared rate-limit storage "
            "before production deployment."
        )

    limiter = Limiter(

        key_func=get_remote_address,

        app=app,

        default_limits=[],

        storage_uri=storage_uri

    )

    # Apply limits to existing API routes

    protected_routes = {

        "/api/login": "5 per minute",

        "/api/register": "5 per hour",

        "/api/upload-image": "20 per hour"

    }

    for rule in app.url_map.iter_rules():

        if rule.rule in protected_routes:

            if "POST" in rule.methods:

                view = app.view_functions[rule.endpoint]

                app.view_functions[rule.endpoint] = (
                    limiter.limit(
                        protected_routes[rule.rule]
                    )(view)
                )

    # ======================================
    # HTTP SECURITY HEADERS
    # ======================================

    @app.after_request
    def add_security_headers(response):

        response.headers["X-Content-Type-Options"] = (
            "nosniff"
        )

        response.headers["X-Frame-Options"] = (
            "DENY"
        )

        response.headers["Referrer-Policy"] = (
            "strict-origin-when-cross-origin"
        )

        response.headers["Permissions-Policy"] = (
            "geolocation=(self), "
            "microphone=(self), "
            "camera=()"
        )

        if request.path.startswith("/api/"):

            response.headers["Cache-Control"] = (
                "no-store"
            )

        if production and request.is_secure:

            response.headers[
                "Strict-Transport-Security"
            ] = "max-age=31536000"

        return response

    # ======================================
    # RATE LIMIT ERROR HANDLER
    # ======================================

    @app.errorhandler(429)
    def rate_limit_error(error):

        return jsonify({

            "ok": False,

            "error": (
                "Too many requests. "
                "Please try again later."
            )

        }), 429

    print("=" * 50)
    print("HOMEKART SECURITY MODULE ENABLED")
    print("Production mode:", production)
    print("Session protection: Enabled")
    print("API rate limiting: Enabled")
    print("Security headers: Enabled")
    print("=" * 50)

    return limiter


# ==========================================
# EMAIL VALIDATION
# ==========================================

def validate_email(email):

    if not isinstance(email, str):

        return False

    email = email.strip()

    if len(email) > 150:

        return False

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return bool(re.fullmatch(pattern, email))


# ==========================================
# MOBILE NUMBER VALIDATION
# ==========================================

def validate_phone(phone):

    if phone is None:

        return False

    phone = str(phone).strip()

    return bool(
        re.fullmatch(r"[6-9][0-9]{9}", phone)
    )


# ==========================================
# PASSWORD VALIDATION
# ==========================================

def validate_password(password):

    if not isinstance(password, str):

        return False, "Invalid password."

    if len(password) < 12:

        return False, (
            "Password must contain at least "
            "12 characters."
        )

    if len(password) > 128:

        return False, "Password is too long."

    return True, "Valid password."


# ==========================================
# PUBLIC REGISTRATION ROLE VALIDATION
# ==========================================

def validate_registration_role(role):

    return role in ("customer", "seller")


# ==========================================
# PRODUCT PRICE VALIDATION
# ==========================================

def validate_price(price):

    from decimal import Decimal, InvalidOperation

    try:

        value = Decimal(str(price))

        return value.is_finite() and value > 0

    except (InvalidOperation, ValueError, TypeError):

        return False


# ==========================================
# STOCK QUANTITY VALIDATION
# ==========================================

def validate_stock(quantity):

    return (
        type(quantity) is int
        and quantity >= 0
    )


# ==========================================
# END OF SECURITY MODULE
# ==========================================
