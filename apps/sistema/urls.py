from django.urls import path
from .views import pagina_inicial, teste_template, pagina_resultado

urlpatterns = [
    path("", pagina_inicial, name="pagina_inicial"),
    path("resultados/",pagina_resultado, name="pagina_resultados"),
    path("teste/", teste_template, name="template_teste"),
]
