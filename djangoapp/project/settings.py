from pathlib import Path
import os
from dotenv import load_dotenv

# find the root folder of my project
BASE_DIR = Path(__file__).resolve().parent.parent

# load secret variables from my .env file so they're not hardcoded in my code
load_dotenv(BASE_DIR.parent / 'dotenv_files' / '.env', override=True)

# where Django saves uploaded files and static files on the server
DATA_DIR = BASE_DIR.parent / 'data' / 'web'

# secret key Django uses internally - never share this publicly
SECRET_KEY = os.getenv('SECRET_KEY', 'change-me')

# DEBUG=1 shows detailed errors, always off in production
DEBUG = bool(int(os.getenv('DEBUG', 0)))

# domains allowed to access my site
ALLOWED_HOSTS = [
    h.strip() for h in os.getenv('ALLOWED_HOSTS', '').split(',')
    if h.strip()
]

# all apps Django needs - first 6 are built-in, rest are mine or installed packages
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'blog',             # my main blog app
    'site_setup',       # handles site-wide settings like logo and title
    'django_summernote',  # rich text editor for writing posts
    'axes',             # blocks users after too many failed login attempts
]

# runs on every request - order matters, Django processes top to bottom
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',        # serves static files
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',         # protects forms from attacks
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'axes.middleware.AxesMiddleware',                    # brute force protection
]

ROOT_URLCONF = 'project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'site_setup.context_processor.context_processor_example',
                'site_setup.context_processor.site_setup',  # passes site settings to every page
            ],
        },
    },
]

WSGI_APPLICATION = 'project.wsgi.application'

# all sensitive database values come from env variables so they never appear in my code
DATABASES = {
    'default': {
        'ENGINE': os.getenv('DB_ENGINE', 'change-me'),
        'NAME': os.getenv('POSTGRES_DB', 'change-me'),
        'USER': os.getenv('POSTGRES_USER', 'change-me'),
        'PASSWORD': os.getenv('POSTGRES_PASSWORD', 'change-me'),
        # Cloud SQL socket path in production
        'HOST': os.getenv('POSTGRES_HOST', 'change-me'),
        'PORT': os.getenv('POSTGRES_PORT', 'change-me'),
        'CONN_MAX_AGE': 60,  # reuse DB connections for 60s instead of reconnecting every request
    }
}

# forces users to pick strong passwords
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Europe/Brussels'
USE_I18N = True
USE_TZ = True

# static files = CSS, JS, images that don't change (whitenoise serves these)
STATIC_URL = '/static/'
STATIC_ROOT = DATA_DIR / 'static'
STATICFILES_STORAGE = 'whitenoise.storage.StaticFilesStorage'

# media files = stuff users upload like cover images
# in development these go local, in production they go to Google Cloud Storage
MEDIA_URL = '/media/'
MEDIA_ROOT = DATA_DIR / 'media'

# defined here so the if not DEBUG block below can use it
GS_BUCKET_NAME = os.getenv('GS_BUCKET_NAME', '')

# domains allowed to send POST requests to my site (needed for HTTPS forms)
CSRF_TRUSTED_ORIGINS = [
    h.strip() for h in os.getenv('CSRF_TRUSTED_ORIGINS', '').split(',')
    if h.strip()
]

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# axes needs to be listed first so it can block logins before Django checks the password
AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

# summernote is the editor I use for writing blog post content
SUMMERNOTE_CONFIG = {
    'summernote': {
        # buttons shown in the editor toolbar
        'toolbar': [
            ['style', ['style']],
            ['font', ['bold', 'italic', 'clear']],
            ['color', ['color']],
            ['para', ['ul', 'ol', 'paragraph', 'hr']],
            ['table', ['table']],
            ['insert', ['link', 'picture']],
            ['view', ['fullscreen', 'codeview', 'undo', 'redo']],
        ],
        'codemirror': {
            'mode': 'htmlmixed',
            'lineNumbers': 'true',
            'lineWrapping': 'true',
            'theme': 'dracula',
        },
    },
    'css': (
        '//cdnjs.cloudflare.com/ajax/libs/codemirror/6.65.7/theme/dracula.min.css',
    ),
    'attachment_filesize_limit': 30 * 1024 * 1024,  # 30MB max upload size
    'attachment_model': 'blog.PostAttachment',
    'attachment_storage_class': 'storages.backends.gcloud.GoogleCloudStorage',
}

# lock account after 3 failed logins for 1 hour
AXES_ENABLED = True
AXES_FAILURE_LIMIT = 3
AXES_COOLOFF_TIME = 1
AXES_RESET_ON_SUCCESS = True

# sends Django error tracebacks to stdout so I can see them in Cloud Run logs
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'django.request': {
            'handlers': ['console'],
            'level': 'ERROR',  # shows the full traceback when a 500 error happens
            'propagate': False,
        },
    },
}

# production-only settings (only runs when DEBUG=0)
if not DEBUG:
    # Cloud Run sits behind a load balancer so I need this to detect HTTPS properly
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

    # cookies only travel over HTTPS
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    # Cloud Run already handles HTTP -> HTTPS redirects so I don't need Django to do it
    SECURE_SSL_REDIRECT = False

    # save all uploaded files to Google Cloud Storage
    # Cloud Run doesn't have permanent disk storage so local uploads would disappear on restart
    DEFAULT_FILE_STORAGE = 'storages.backends.gcloud.GoogleCloudStorage'

    # don't set per-object ACLs - my bucket already has public read at the bucket level
    # setting 'publicRead' here on top of that causes a 500 error on every upload
    GS_DEFAULT_ACL = None
    GS_QUERYSTRING_AUTH = False

    MEDIA_URL = f'https://storage.googleapis.com/{GS_BUCKET_NAME}/'
