from django.apps import AppConfig
import os
from django.conf import settings
import firebase_admin
from firebase_admin import credentials

firebase_adminsdk = os.getenv("FIREBASE_ADMIN")

class SistemaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sistema"

    def ready(self):
        
        cred_path = os.path.join(settings.BASE_DIR, firebase_adminsdk)
        cred = credentials.Certificate(cred_path)
        
        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)