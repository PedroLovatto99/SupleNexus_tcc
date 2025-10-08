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

def classify_whey_type(title):
    """
    Classifica o tipo de whey com base na lista exata de nomes de produtos.
    """
    title_lower = title.lower()

    # --- HIPERCALÓRICOS (Têm prioridade) ---
    hipercaloricos = ['whey pro 1kg', 'whey one refil 900g']
    if any(name in title_lower for name in hipercaloricos):
        return 'hipercalorico'

    # --- BLENDS 3W (Concentrado + Isolado + Hidrolisado) ---
    blends_3w = ['top whey 3w', '3w whey protein']
    if any(name in title_lower for name in blends_3w):
        return '3w' # Usaremos o selo de hidrolisado

    # --- BLENDS (Concentrado + Isolado) ---
    blends = ['whey blend']
    if any(name in title_lower for name in blends):
        return 'blend' # Usaremos o selo de isolado

    # --- PUROS (Do mais raro para o mais comum) ---
    if 'whey protein hidrolisado' in title_lower:
        return 'hidrolisado'
    
    if 'whey protein isolado' in title_lower or 'isowhey' in title_lower or 'iso whey zero' in title_lower:
        return 'isolado'
    
    # --- CONCENTRADOS (Se não for nenhum dos acima, provavelmente é concentrado) ---
    concentrados = [
        'dose whey protein concentrado', 'basic whey protein', 'medium whey protein',
        '(top) whey protein concentrado', 'whey e egg', '100% whey',
        'whey protein dr. peanut', 'whey protein concentrado', 'my whey'
    ]
    if any(name in title_lower for name in concentrados):
        return 'concentrado'

    # Se não se encaixar em nenhuma regra específica de whey, não retorna tipo
    return None


def pagina_resultado(request):
    query_original = request.GET.get('q', '').strip()
    sort_order = request.GET.get('sort', 'price_asc')
    
    contexto = {"query": query_original, "dados": []}
    
    if not query_original:
        return render(request, "resultados.html", contexto)

    dados_ia = analyze_user_query(query_original)
    
    if not dados_ia.get("is_suplemento"):
        contexto["erro"] = "Sua busca não parece ser sobre suplementos."
        return render(request, "resultados.html", contexto)

    resultados_qs = ProductResult.objects.all()

    tags = dados_ia.get("tags_de_busca", [])
    if tags:
        for tag in tags:
            resultados_qs = resultados_qs.filter(title__icontains=tag)

    filtros_ia = dados_ia.get("filtros", {})
    
    if filtros_ia.get("marca"):
        marca_key = filtros_ia["marca"]
        resultados_qs = resultados_qs.filter(site__scraper_key=marca_key)
    
    if filtros_ia.get("preco_maximo"):
        preco_max = float(filtros_ia["preco_maximo"])
        resultados_qs = resultados_qs.filter(price__lte=preco_max)

    medidas = filtros_ia.get("medidas", [])
    if medidas:
        for medida in medidas:
            resultados_qs = resultados_qs.filter(title__icontains=medida)

    if filtros_ia.get("caracteristicas") and "aprovada anvisa" in filtros_ia["caracteristicas"]:
        resultados_qs = resultados_qs.filter(site__scraper_key__in=MARCAS_APROVADAS_ANVISA)

    if sort_order == 'price_desc':
        lista_de_suplementos = list(resultados_qs.order_by('-price').distinct())
    else:
        lista_de_suplementos = list(resultados_qs.order_by('price').distinct())
    
    dados_formatados = []

    for produto in lista_de_suplementos:
        marca_aprovada = produto.site.scraper_key in MARCAS_APROVADAS_ANVISA
        
        # --- NOVIDADE: Classifica o whey aqui ---
        whey_type = classify_whey_type(produto.title)
        
        dados_formatados.append({
            'id': produto.id,
            'nome': produto.title,
            'preco': produto.price,
            'imagem_url': produto.image_url,
            'link': produto.link,
            'rating': produto.rating,
            'marca_aprovada': marca_aprovada,
            'whey_type': whey_type  # Adiciona o tipo de whey ao dicionário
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