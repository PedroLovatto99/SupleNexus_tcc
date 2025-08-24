from django.apps import AppConfig
import os
from django.conf import settings
import firebase_admin
from firebase_admin import credentials

class SistemaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sistema"

    def ready(self):
        
        cred_path = os.path.join(settings.BASE_DIR, 'suplenexus-firebase-adminsdk-fbsvc-8743a93207.json')
        cred = credentials.Certificate(cred_path)
        
        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)