from django.urls import path
from .views import teste_template

urlpatterns = [
    path("teste/", teste_template, name="metasearch_max"),
]
