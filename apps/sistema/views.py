from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from firebase_admin import firestore
from google.cloud.firestore_v1.base_query import FieldFilter, And
from ..inteligencia_artificial.services.gemini import analyze_user_query
from unidecode import unidecode
from .models import *

import re

MARCAS_APROVADAS_ANVISA = [
    'darklab', 'maxtitanium', 'probiótica', 'integralmedica', 'growth', 
]

def pagina_inicial(request):

    return render(request, "index.html")

# def pagina_resultado(request):
#     query = request.GET.get('q', '').strip()
#     lista_de_suplementos = []

#     if query:
#         db = firestore.client()
#         palavras_da_busca = query.lower().split()
        
#         colecao_ref = db.collection("suplementos")
        
#         for palavra in palavras_da_busca:

#             campo_de_busca = f'tags_de_busca.tag_{palavra}'
            
#             colecao_ref = colecao_ref.where(field_path=campo_de_busca, op_string='==', value=True)
            
#         docs = colecao_ref.stream()
        
#         for suplemento_doc in docs:
#             dados_suplemento = suplemento_doc.to_dict()
#             dados_suplemento['id'] = suplemento_doc.id
#             lista_de_suplementos.append(dados_suplemento)
            
#     return render(request, "resultados.html", {"dados": lista_de_suplementos, "query": query})

def pagina_resultado(request):
    query_original = request.GET.get('q', '').strip()
    # 1. Lê o parâmetro de ordenação da URL. O padrão é 'price_asc' (menor preço).
    sort_order = request.GET.get('sort', 'price_asc')
    
    contexto = {"query": query_original, "dados": []}
    
    if not query_original:
        return render(request, "resultados.html", contexto)

    # --- ETAPA 1: PRÉ-PROCESSAMENTO COM IA ---
    # A IA analisa a intenção do usuário e retorna um JSON estruturado
    dados_ia = analyze_user_query(query_original)
    
    # Se a IA não entender ou a busca não for sobre suplementos
    if not dados_ia.get("is_suplemento"):
        contexto["erro"] = "Sua busca não parece ser sobre suplementos."
        return render(request, "resultados.html", contexto)

    # --- ETAPA 2: CONSTRUÇÃO DA CONSULTA COM O ORM DO DJANGO ---
    
    # Começa com todos os produtos no banco de dados
    resultados_qs = ProductResult.objects.all()

    # a. Adiciona filtros de tags (para o nome do produto)
    tags = dados_ia.get("tags_de_busca", [])
    if tags:
        for tag in tags:
            # Filtra o campo 'title' por cada tag, ignorando maiúsculas/minúsculas
            resultados_qs = resultados_qs.filter(title__icontains=tag)

    # b. Adiciona filtros específicos extraídos pela IA
    filtros_ia = dados_ia.get("filtros", {})
    
    # Filtro de MARCA
    if filtros_ia.get("marca"):
        # A IA já nos dá a 'scraper_key' correta (ex: "growth", "maxtitanium")
        marca_key = filtros_ia["marca"]
        # Usa '__' para filtrar através da ForeignKey 'site'
        resultados_qs = resultados_qs.filter(site__scraper_key=marca_key)
    
    # Filtro de PREÇO
    if filtros_ia.get("preco_maximo"):
        preco_max = float(filtros_ia["preco_maximo"])
        # '__lte' significa 'less than or equal to' (menor ou igual a)
        resultados_qs = resultados_qs.filter(price__lte=preco_max)

    # Filtro de MEDIDAS (para buscas como "creatina 300g")
    medidas = filtros_ia.get("medidas", [])
    if medidas:
        for medida in medidas:
            resultados_qs = resultados_qs.filter(title__icontains=medida)

    # Lógica de negócio para a ANVISA
    if filtros_ia.get("caracteristicas") and "aprovada anvisa" in filtros_ia["caracteristicas"]:
        resultados_qs = resultados_qs.filter(site__scraper_key__in=MARCAS_APROVADAS_ANVISA)

    # --- ETAPA 3: EXECUÇÃO E ORDENAÇÃO DINÂMICA ---
    
    # 2. Define a ordenação com base no parâmetro 'sort'
    if sort_order == 'price_desc':
        # Ordena do maior para o menor preço ('-price')
        lista_de_suplementos = list(resultados_qs.order_by('-price').distinct())
    else:
        # Por padrão (ou se for 'price_asc'), ordena do menor para o maior
        lista_de_suplementos = list(resultados_qs.order_by('price').distinct())
    
    # --- ETAPA 4: PREPARAÇÃO DOS DADOS PARA O TEMPLATE ---
    # Formata os objetos do model em dicionários para o template

    dados_formatados = []

    for produto in lista_de_suplementos:
        # --- LÓGICA DO SELO ANVISA MOVIDA PARA DENTRO DO LOOP ---
        # Verifica se a scraper_key do site deste produto está na sua lista
        marca_aprovada = produto.site.scraper_key in MARCAS_APROVADAS_ANVISA
        
        dados_formatados.append({
            'id': produto.id,
            'nome': produto.title,
            'preco': produto.price,
            'imagem_url': produto.image_url,
            'link': produto.link,
            'rating': produto.rating,
            'marca_aprovada': marca_aprovada
        })

    contexto["dados"] = dados_formatados
    return render(request, "resultados.html", contexto)


def faq_view(request):
    return render(request, "faq.html")


def login_view(request):
    login_form = AuthenticationForm(data=request.POST or None)
    if request.method == 'POST':
        if login_form.is_valid():
            username = login_form.cleaned_data.get('username')
            password = login_form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('pagina_inicial')
    return render(request, 'login.html', {'login_form': login_form})


def logout_view(request):
    logout(request)
    return redirect('pagina_inicial')


def teste_template(request):
    db = firestore.client()
    lista_de_suplementos = []
    todos_os_suplementos = db.collection("suplementos").stream()
    
    for suplemento_doc in todos_os_suplementos:
        dados_suplemento = suplemento_doc.to_dict()
        
        dados_suplemento['id'] = suplemento_doc.id
        
        lista_de_suplementos.append(dados_suplemento)
        
    return render(request, "teste.html", {"dados": lista_de_suplementos})