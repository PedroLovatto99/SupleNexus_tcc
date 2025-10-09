from django.urls import path
from .views import pagina_inicial, pagina_resultado, faq_view, login_view, logout_view, criarConta, criar_alerta_view, perfil, excluir_alerta

urlpatterns = [
    path("", pagina_inicial, name="pagina_inicial"),
    path("resultados/",pagina_resultado, name="pagina_resultados"),
    path("faq/", faq_view, name="pagina_faq"),
    path("login/", login_view, name='login'), 
    path("logout/", logout_view, name='logout'),
    path("registrar/", criarConta.as_view(), name="criar_usuario"),
    path("perfil/", perfil, name="pagina_perfil"),
    path("perfil/excluir-alerta/<int:alerta_id>/", excluir_alerta, name="excluir_alerta"),
    path("criar-alerta/", criar_alerta_view, name="criar_alerta"),
]

