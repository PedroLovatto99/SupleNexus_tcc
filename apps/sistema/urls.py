from django.urls import path
from .views import pagina_inicial, teste_template

urlpatterns = [
    path("", pagina_inicial, name="pagina_inicial"),
    path("teste/", teste_template, name="template_teste"),
]
