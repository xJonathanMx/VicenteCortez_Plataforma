"""
Configuración del proyecto Vicente Cortez — Ficha digital.

Las credenciales se leen desde variables de entorno (archivo .env), nunca
desde el código (RNF Seguridad-02). Sin DATABASE_URL se usa SQLite local.
"""
import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(nombre, defecto=False):
    return os.getenv(nombre, str(defecto)).lower() in ("1", "true", "si", "yes")


SECRET_KEY = os.getenv("SECRET_KEY", "dev-inseguro-cambiar-en-produccion")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.getenv("CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]

# Render entrega la dirección pública del servicio (xxx.onrender.com) en esta variable:
# se agrega sola para que la plataforma funcione antes de conectar el dominio propio.
RENDER_HOST = os.getenv("RENDER_EXTERNAL_HOSTNAME", "")
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_HOST}")

INSTALLED_APPS = [
    # Una sola app con TODOS los modelos (core/models.py) y una sola migración.
    # Las carpetas clientes/, catalogo/, fichas/, seguimiento/, metas/, beneficios/
    # y reportes/ quedan solo con vistas, formularios y servicios (no son apps).
    # core va primero para que su createsuperuser reemplace al de Django.
    "core",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# Django Debug Toolbar: solo en desarrollo y si está instalado (pip install django-debug-toolbar).
# No va en requirements.txt: en producción (Render/Docker) no se instala ni se carga.
try:
    import debug_toolbar  # noqa: F401
    DEBUG_TOOLBAR = DEBUG
except ImportError:
    DEBUG_TOOLBAR = False
if DEBUG_TOOLBAR:
    INSTALLED_APPS.append("debug_toolbar")
    MIDDLEWARE.append("debug_toolbar.middleware.DebugToolbarMiddleware")

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.navegacion",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Base de datos: Supabase (Postgres) vía DATABASE_URL, o SQLite en desarrollo.
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        ssl_require=env_bool("DB_SSL", False),
    )
}
# El pooler de Supabase no garantiza cursores del lado del servidor, y cada uno suma idas y vueltas a la base.
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

AUTH_USER_MODEL = "core.Usuario"
AUTHENTICATION_BACKENDS = ["core.backends.RunBackend"]
# La sesión va en una cookie firmada con SECRET_KEY (no legible ni alterable por el usuario):
# así cada página se ahorra una consulta a la base, que con Supabase es una ida y vuelta de red.
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
SESSION_COOKIE_HTTPONLY = True
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "inicio"
LOGOUT_REDIRECT_URL = "login"

# RNF Seguridad-01: contraseñas con hash (PBKDF2 por defecto de Django).
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True
# Sin separador automático: rompe números en formularios (ej. "2 026"). Los montos usan el filtro |pesos.
USE_THOUSAND_SEPARATOR = False

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage" if not DEBUG
                    else "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Correo (recuperar contraseña, recordatorios y valoraciones).
# Por defecto la cuenta de correo se configura desde la plataforma (Valoraciones > Canales y mensajes).
# Se puede forzar otro backend con la variable EMAIL_BACKEND en el .env.
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", "core.correo.BackendConfigurable")
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "Peluquería Vicente Cortez <no-responder@vicentecortez.cl>")

# Canales por los que se envían valoraciones y recordatorios.
# Por ahora SOLO correo. Para activar WhatsApp más adelante: CANALES_ENVIO=email,whatsapp
CANALES_ENVIO = [c.strip() for c in os.getenv("CANALES_ENVIO", "email").split(",") if c.strip()]

# WhatsApp Cloud API (Meta). Sin token, los envíos se simulan y quedan en el log.
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "")
WHATSAPP_PHONE_ID = os.getenv("WHATSAPP_PHONE_ID", "")

# URL pública con la que se arman los enlaces de valoración que recibe el cliente.
SITIO_URL = os.getenv("SITIO_URL", "http://127.0.0.1:8000")

# Reglas de negocio configurables.
VALORACION_PLAZO_DIAS = int(os.getenv("VALORACION_PLAZO_DIAS", "7"))     # RF-VS-10
ENVIO_MAX_INTENTOS = int(os.getenv("ENVIO_MAX_INTENTOS", "3"))           # RNF Confiabilidad-02
AVISO_VENCIMIENTO_DIAS = int(os.getenv("AVISO_VENCIMIENTO_DIAS", "15"))  # RF-GC-16 / RF-PA-02
# PROVISIONAL (presentación): botones de ingreso rápido por rol en el login. Activo en desarrollo;
# en un servidor público solo si INGRESO_RAPIDO=1. Quitar antes de producción.
INGRESO_RAPIDO = env_bool("INGRESO_RAPIDO", DEBUG)

# RNF Seguridad-04: HTTPS obligatorio fuera de desarrollo.
# Solo para probar en local sin certificado (p. ej. Docker en localhost) se usa SECURE_SSL_REDIRECT=False:
# así tampoco se exigen cookies "secure", que el navegador no envía por http y bloquearían el login.
if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = SECURE_SSL_REDIRECT
    CSRF_COOKIE_SECURE = SECURE_SSL_REDIRECT
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30 if SECURE_SSL_REDIRECT else 0

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"seguimiento": {"handlers": ["console"], "level": "INFO"}},
}

# Los comentarios de tablas/columnas se aplican en Postgres (Supabase); SQLite no los soporta.
SILENCED_SYSTEM_CHECKS = ["fields.W163", "models.W046"]

# Debug Toolbar solo se muestra a peticiones desde este computador.
INTERNAL_IPS = ["127.0.0.1"]
