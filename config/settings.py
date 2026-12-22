import os
import secrets
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent
# Clé du journal : hors de la base et hors de Git, créée au premier lancement.
_cle = BASE_DIR / "journal.cle"
if not _cle.exists():
    _cle.write_text(secrets.token_hex(32))
JOURNAL_CLE = _cle.read_text().strip()
_secret = BASE_DIR / "django.cle"
if not _secret.exists():
    _secret.write_text(secrets.token_hex(32))
SECRET_KEY = _secret.read_text().strip()
# KEK : variable d'environnement ; à défaut (démo), fichier local hors Git.
_kek = os.environ.get("DATASHIELD_KEK")
if not _kek:
    _f = BASE_DIR / "kek.cle"
    if not _f.exists():
        _f.write_text(secrets.token_hex(32))
    _kek = _f.read_text().strip()
KEK = bytes.fromhex(_kek)
if len(KEK) != 32:
    raise ValueError("DATASHIELD_KEK : 64 caractères hexadécimaux attendus")
DEBUG = True  # démo locale uniquement
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes",
                  "django.contrib.sessions", "core"]
MIDDLEWARE = ["django.contrib.sessions.middleware.SessionMiddleware",
              "django.middleware.csrf.CsrfViewMiddleware",
              "django.contrib.auth.middleware.AuthenticationMiddleware"]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "OPTIONS": {"context_processors": ["django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth"]}}]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher",
                    "django.contrib.auth.hashers.PBKDF2PasswordHasher"]
AUTH_USER_MODEL = "core.Utilisateur"
LOGIN_URL = "/connexion/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/connexion/"
USE_TZ = True
TIME_ZONE = "Africa/Douala"
LANGUAGE_CODE = "fr"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
