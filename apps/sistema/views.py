from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from ..inteligencia_artificial.services.gemini import analyze_user_query
from .models import *
from django.views.generic import *
from django.contrib.auth.models import User
from .forms import *
from django.urls import reverse_lazy
from .forms import CustomUserCreationForm
from collections import Counter
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.core.cache import cache
from django.db.models import Q
import re
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from functools import reduce
import operator

MARCAS_APROVADAS_ANVISA = [
    'darklab', 'maxtitanium', 'probiótica', 'integralmedica', 'growth', 'dux', 'soldiers', 'blackskull', 'nutrify' 
]

def pagina_inicial(request):

    return render(request, "index.html")

def pagina_inicial(request):
    contexto = {}
    
    if request.user.is_authenticated:
        usuario = request.user
        historico = HistoricoBusca.objects.filter(usuario=usuario)[:50]
        
        recomendacoes = {}
        if historico:
            todas_as_palavras = []
            palavras_ignoradas = ['de', 'da', 'do', 'para', 'com', 'a', 'o', 'e', 'em']

            for item in historico:
                palavras = re.findall(r'\b\w+\b', item.termo_busca.lower())
                for palavra in palavras:
                    if palavra not in palavras_ignoradas and not palavra.isdigit() and len(palavra) > 2:
                        todas_as_palavras.append(palavra)
            
            contador = Counter(todas_as_palavras)
            
            # --- MUDANÇA 1: Pegar os 2 termos mais comuns, em vez de 3 ---
            termos_principais = [termo for termo, contagem in contador.most_common(2)]
            
            for termo in termos_principais:
                # --- MUDANÇA 2: Buscar 3 produtos para cada termo, em vez de 4 ---
                produtos_qs = ProductResult.objects.filter(title__icontains=termo).order_by('?')[:3]
                
                if produtos_qs.exists():
                    produtos_formatados = []
                    for produto in produtos_qs:
                        produtos_formatados.append({
                            'id': produto.id,
                            'nome': produto.title,
                            'preco': produto.price,
                            'imagem_url': produto.image_url,
                            'link': produto.link,
                            'rating': produto.rating,
                            'marca_aprovada': produto.site.scraper_key in MARCAS_APROVADAS_ANVISA,
                            'whey_type': classify_whey_type(produto.title)
                        })
                    recomendacoes[termo.capitalize()] = produtos_formatados

        contexto['recomendacoes'] = recomendacoes
    
    return render(request, "index.html", contexto)


def classify_whey_type(title):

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
    
    # --- NOVOS FILTROS LIDOS DA URL ---
    whey_tipo = request.GET.get('whey_tipo', '')
    creapure_only = request.GET.get('creapure_only', '')
    
    paginate_by = 9
    
    contexto = {"query": query_original, "dados": []}
    
    if not query_original:
        return render(request, "resultados.html", contexto)
    
    if request.user.is_authenticated:
        HistoricoBusca.objects.create(
            usuario=request.user, 
            termo_busca=query_original
        )

    # --- ETAPA 1: PRÉ-PROCESSAMENTO COM IA ---
    dados_ia = analyze_user_query(query_original)
    
    if not dados_ia.get("is_suplemento"):
        contexto["erro"] = "Sua busca não parece ser sobre suplementos."
        return render(request, "resultados.html", contexto)

    # --- ETAPA 2: CONSTRUÇÃO DA CONSULTA COM O ORM DO DJANGO ---
    resultados_qs = ProductResult.objects.all()

    # a. Adiciona filtros de tags
    tags = dados_ia.get("tags_de_busca", [])
    if tags:
        for tag in tags:
            resultados_qs = resultados_qs.filter(title__icontains=tag)

    # b. Adiciona filtros específicos extraídos pela IA
    filtros_ia = dados_ia.get("filtros", {})
    
    if filtros_ia.get("marca"):
        marca_key = filtros_ia.get("marca")
        resultados_qs = resultados_qs.filter(site__scraper_key=marca_key)
    
    if filtros_ia.get("preco_maximo"):
        preco_max = float(filtros_ia["preco_maximo"])
        resultados_qs = resultados_qs.filter(price__lte=preco_max)

    medidas = filtros_ia.get("medidas", [])
    if medidas:
        for medida in medidas:
            match = re.match(r'(\d+)([a-zA-Z]+)', medida)
            if match:
                numero = match.group(1); unidade = match.group(2)
                medida_com_espaco = f"{numero} {unidade}"
                resultados_qs = resultados_qs.filter(Q(title__icontains=medida) | Q(title__icontains=medida_com_espaco))
            else:
                resultados_qs = resultados_qs.filter(title__icontains=medida)

    if filtros_ia.get("caracteristicas") and "aprovada anvisa" in filtros_ia.get("caracteristicas"):
        resultados_qs = resultados_qs.filter(site__scraper_key__in=MARCAS_APROVADAS_ANVISA)

    
    # 1. Filtro de Creapure
    if creapure_only == 'on':
        resultados_qs = resultados_qs.filter(title__icontains='creapure')

    # 2. Filtro de Tipo de Whey (replicando a lógica do classify_whey_type com Q objects)
    if whey_tipo:
        if whey_tipo == 'hipercalorico':
            hipercaloricos_q = Q(title__icontains='whey pro 1kg') | Q(title__icontains='whey one refil 900g')
            resultados_qs = resultados_qs.filter(hipercaloricos_q)
        
        elif whey_tipo == '3w':
            blends_3w_q = Q(title__icontains='top whey 3w') | Q(title__icontains='3w whey protein')
            resultados_qs = resultados_qs.filter(blends_3w_q)
        
        elif whey_tipo == 'blend':
            resultados_qs = resultados_qs.filter(title__icontains='whey blend')
        
        elif whey_tipo == 'hidrolisado':
            resultados_qs = resultados_qs.filter(title__icontains='whey protein hidrolisado')
        
        elif whey_tipo == 'isolado':
            isolado_q = Q(title__icontains='whey protein isolado') | Q(title__icontains='isowhey') | Q(title__icontains='iso whey zero')
            resultados_qs = resultados_qs.filter(isolado_q)
        
        elif whey_tipo == 'concentrado':
            concentrados = [
                'dose whey protein concentrado', 'basic whey protein', 'medium whey protein',
                '(top) whey protein concentrado', 'whey e egg', '100% whey',
                'whey protein dr. peanut', 'whey protein concentrado', 'my whey'
            ]
            # Cria uma lista de Q objects e os une com o operador OR
            concentrados_q = reduce(operator.or_, [Q(title__icontains=name) for name in concentrados])
            resultados_qs = resultados_qs.filter(concentrados_q)

    
    if sort_order == 'price_desc':
        ordered_qs = resultados_qs.order_by('-price').distinct()
    else:
        ordered_qs = resultados_qs.order_by('price').distinct()
    
    paginator = Paginator(ordered_qs, paginate_by) 
    page_number = request.GET.get('page', 1)
    
    try:
        lista_page = paginator.page(page_number)
    except PageNotAnInteger:
        lista_page = paginator.page(1)
    except EmptyPage:
        lista_page = paginator.page(paginator.num_pages)

    dados_formatados = []
    
    for produto in lista_page: 
        marca_aprovada = produto.site.scraper_key in MARCAS_APROVADAS_ANVISA
        whey_type = classify_whey_type(produto.title) 
        
        dados_formatados.append({
            'id': produto.id,
            'nome': produto.title,
            'preco': produto.price,
            'imagem_url': produto.image_url,
            'link': produto.link,
            'rating': produto.rating,
            'marca_aprovada': marca_aprovada,
            'whey_type': whey_type
        })

    alertas_ids = []
    if request.user.is_authenticated:
        alertas_ids = Alerta.objects.filter(usuario=request.user).values_list('produto_alerta_id', flat=True)
        alertas_ids = list(alertas_ids)

    contexto['lista_page'] = lista_page
    contexto["dados"] = dados_formatados
    
    # Adiciona a lista de alertas ao contexto
    contexto["alertas_ids"] = alertas_ids 
    
    return render(request, "resultados.html", contexto)
def faq_view(request):
    perguntas_faq = Faq.objects.all()
    return render(request, "faq.html", {'dados': perguntas_faq})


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


class criarConta(CreateView):
    model = User
    form_class = CustomUserCreationForm
    template_name = 'criar_conta.html'
    success_url = reverse_lazy('pagina_inicial')

    # Adicione este método para enviar a variável ao template com segurança
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pega o 'next' do POST ou do GET, ou usa vazio se não existir
        context['next_url'] = self.request.POST.get('next') or self.request.GET.get('next') or ''
        return context

    def get_success_url(self):
        next_url = self.request.POST.get('next') or self.request.GET.get('next')
        if next_url:
            return next_url
        return super().get_success_url()

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

@login_required
def perfil(request):

    alertas_do_usuario = Alerta.objects.filter(usuario=request.user).order_by('produto_alerta__title')
    
    contexto = {
        'alertas': alertas_do_usuario
    }
    return render(request, 'perfil.html', contexto)

@login_required
@require_POST 
def editar_alerta_view(request):
    try:
        alerta_id = request.POST.get('alerta_id')
        novo_preco = request.POST.get('preco_desejado')

        if not alerta_id or not novo_preco:
            return JsonResponse({'success': False, 'message': 'Dados incompletos.'}, status=400)

        # Busca o alerta, garantindo que ele pertence ao usuário logado
        alerta = get_object_or_404(Alerta, id=alerta_id, usuario=request.user)
        
        # Atualiza o preço do alerta
        alerta.preco_alerta = novo_preco
        alerta.save()
        
        return JsonResponse({'success': True, 'message': 'Alerta atualizado com sucesso!'})

    except Alerta.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Alerta não encontrado.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

@login_required
def excluir_alerta(request, alerta_id):

    alerta = get_object_or_404(Alerta, id=alerta_id, usuario=request.user)
    
    if request.method == 'POST':
        alerta.delete()
        return redirect('pagina_perfil')
    
    return redirect('pagina_perfil')


@login_required
@require_POST # Garante que esta view só aceita requisições POST
def criar_alerta_view(request):
    try:
        product_id = request.POST.get('product_id')
        preco_desejado = request.POST.get('preco_desejado')
        usuario = request.user

        if not product_id or not preco_desejado:
            return JsonResponse({'success': False, 'message': 'Dados incompletos.'}, status=400)

        produto = ProductResult.objects.get(id=product_id)
        
        alerta, criado = Alerta.objects.update_or_create(
            usuario=usuario,
            produto_alerta=produto,
            defaults={'preco_alerta': preco_desejado}
        )
        
        mensagem = "Alerta criado com sucesso!" if criado else "Alerta atualizado com sucesso!"
        return JsonResponse({'success': True, 'message': mensagem})

    except ProductResult.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Produto não encontrado.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)