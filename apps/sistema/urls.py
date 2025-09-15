from django.urls import path
from .views import pagina_inicial, teste_template, pagina_resultado, login_view, logout_view

urlpatterns = [
    path("", pagina_inicial, name="pagina_inicial"),
    path("resultados/",pagina_resultado, name="pagina_resultados"),
    path("login/", login_view, name='login'), 
    path("logout/", logout_view, name='logout'),
    path("teste/", teste_template, name="template_teste"),
]
