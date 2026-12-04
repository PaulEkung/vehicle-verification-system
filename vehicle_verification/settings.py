"""
Django settings for the Vehicle Document Verification school project.

Two directory concepts matter here because this project is meant to be
packaged into a standalone Windows .exe with PyInstaller:

- BASE_DIR: where bundled, READ-ONLY resources live (templates, static
  files, the Haar Cascade XML, the portable Tesseract binary). When
  frozen by PyInstaller this is a temp extraction folder.
- RUNTIME_DIR: where WRITABLE data lives (the SQLite db, uploaded
  images). This must be the folder next to the .exe, not the temp
  extraction folder, so data survives between runs.
"""
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Running as a PyInstaller-built exe.
    BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    RUNTIME_DIR = Path(sys.executable).resolve().parent
    IS_FROZEN = True
else:
    # Normal "python manage.py runserver" development mode.
    BASE_DIR = Path(__file__).resolve().parent.parent
    RUNTIME_DIR = BASE_DIR
    IS_FROZEN = False

SECRET_KEY = "django-insecure-school-project-key-change-me"

# True during normal development (helpful error pages, runserver serves
# static files automatically). False in the packaged exe.
DEBUG = not IS_FROZEN

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "verification",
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

ROOT_URLCONF = "vehicle_verification.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "vehicle_verification.wsgi.application"

# Database lives NEXT TO THE EXE (RUNTIME_DIR), not inside the bundle,
# so records persist across runs.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": RUNTIME_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
# collectstatic output gets bundled as a PyInstaller data folder (read-only is fine).
STATIC_ROOT = BASE_DIR / "staticfiles"
if IS_FROZEN:
    STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# Uploaded images must be WRITABLE, so this lives next to the exe too.
MEDIA_URL = "/media/"
MEDIA_ROOT = RUNTIME_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Tesseract executable location. Checked in order:
#   1. Bundled portable copy at bin/tesseract/tesseract.exe (used by the
#      packaged .exe -- see BUILD_WINDOWS.md)
#   2. The standard Windows install location (used during normal dev,
#      once you've run the Tesseract installer on your own machine)
#   3. None, meaning "assume it's on the system PATH"
_bundled_tesseract = RUNTIME_DIR / "bin" / "tesseract" / "tesseract.exe"
_standard_install = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")

if _bundled_tesseract.exists():
    TESSERACT_CMD = str(_bundled_tesseract)
elif _standard_install.exists():
    TESSERACT_CMD = str(_standard_install)
else:
    TESSERACT_CMD = None

# Path to the Haar Cascade XML used for plate detection (bundled, read-only).
HAAR_CASCADE_PATH = BASE_DIR / "verification" / "haarcascade_russian_plate_number.xml"