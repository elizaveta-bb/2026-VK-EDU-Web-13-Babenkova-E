import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

RUNNING_IN_DOCKER = os.getenv("DJANGO_RUNNING_IN_DOCKER") == "1"
if not RUNNING_IN_DOCKER:
    load_dotenv(BASE_DIR / ".env.local")

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.getenv("DJANGO_DEBUG", "True").strip().lower() in ("true", "1", "yes")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1"
    ).split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "questions",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if DEBUG:
    INSTALLED_APPS += ["debug_toolbar"]
    MIDDLEWARE.insert(1, "debug_toolbar.middleware.DebugToolbarMiddleware")
    INTERNAL_IPS = ["127.0.0.1", "::1"]
    if RUNNING_IN_DOCKER:
        DEBUG_TOOLBAR_CONFIG = {
            "SHOW_TOOLBAR_CALLBACK": "debug_toolbar.middleware.show_toolbar_with_docker",
        }

ROOT_URLCONF = "application.urls"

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
                "questions.context_processors.sidebar",
            ],
        },
    },
]

WSGI_APPLICATION = "application.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.environ["POSTGRES_PORT"],
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "core:login"
LOGIN_REDIRECT_URL = "questions:index"
LOGOUT_REDIRECT_URL = "questions:index"
CSRF_FAILURE_VIEW = "core.views.csrf_failure"

LANGUAGE_CODE = "ru"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


REDIS_HOST = os.getenv("REDIS_HOST", "redis" if RUNNING_IN_DOCKER else "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_CACHE_DB = int(os.getenv("REDIS_CACHE_DB", "0"))
REDIS_BROKER_DB = int(os.getenv("REDIS_BROKER_DB", "1"))
REDIS_BEAT_DB = int(os.getenv("REDIS_BEAT_DB", "2"))

if len({REDIS_CACHE_DB, REDIS_BROKER_DB, REDIS_BEAT_DB}) != 3:
    raise ValueError("Для кэша, очереди и расписания задайте разные Redis DB.")


def redis_url(database):
    return f"redis://{REDIS_HOST}:{REDIS_PORT}/{database}"


CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": redis_url(REDIS_CACHE_DB),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
            "SOCKET_CONNECT_TIMEOUT": 1,
            "SOCKET_TIMEOUT": 1,
        },
        "TIMEOUT": 600,
    }
}

CELERY_BROKER_URL = redis_url(REDIS_BROKER_DB)
CELERY_BROKER_CONNECTION_TIMEOUT = 2
CELERY_BROKER_TRANSPORT_OPTIONS = {
    "socket_connect_timeout": 2,
    "socket_timeout": 2,
    "retry_on_timeout": False,
}
CELERY_TASK_IGNORE_RESULT = True
CELERY_RESULT_BACKEND = redis_url(REDIS_BEAT_DB)
CELERY_BEAT_SCHEDULER = "redbeat.RedBeatScheduler"
CELERY_REDBEAT_REDIS_URL = redis_url(REDIS_BEAT_DB)
SIDEBAR_REFRESH_SECONDS = int(os.getenv("SIDEBAR_REFRESH_SECONDS", "300"))
CELERY_BEAT_SCHEDULE = {
    "refresh-popular-tags": {
        "task": "questions.tasks.refresh_popular_tags",
        "schedule": SIDEBAR_REFRESH_SECONDS,
    },
    "refresh-best-members": {
        "task": "questions.tasks.refresh_best_members",
        "schedule": SIDEBAR_REFRESH_SECONDS,
    },
}

CENTRIFUGO_API_URL = os.getenv(
    "CENTRIFUGO_API_URL",
    "http://centrifugo:8000/api" if RUNNING_IN_DOCKER else "http://127.0.0.1:8001/api",
)
CENTRIFUGO_API_KEY = os.getenv("CENTRIFUGO_HTTP_API_KEY", "")
CENTRIFUGO_TOKEN_SECRET = os.getenv("CENTRIFUGO_CLIENT_TOKEN_HMAC_SECRET_KEY", "")
CENTRIFUGO_WS_PATH = os.getenv("CENTRIFUGO_WS_PATH", "/connection/websocket")

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.getenv("EMAIL_HOST", "maildev" if RUNNING_IN_DOCKER else "127.0.0.1")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "1025"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "False").lower() in ("true", "1", "yes")
EMAIL_TIMEOUT = 8
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "AskBabenkova <noreply@example.test>")
SITE_URL = os.getenv("SITE_URL", "http://127.0.0.1:8000").rstrip("/")
