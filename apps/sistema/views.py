from django.shortcuts import render
from firebase_admin import firestore
from google.cloud.firestore_v1.base_query import FieldFilter
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect
from ..inteligencia_artificial.services.gemini import analyze_user_query

MARCAS_APROVADAS_ANVISA = [
    'darklab', 'max titanium', 'probiótica', 'integralmedica', 'growth', 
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
    lista_de_suplementos = []
    
    if not query_original:
        return render(request, "resultados.html", {"dados": [], "query": ""})

    # --- ETAPA 1: PRÉ-PROCESSAMENTO COM IA ---
    dados_ia = analyze_user_query(query_original)
    
    # DEBUG 1: Vamos ver o que a IA retornou
    print("-----------------------------------------")
    print(f"DEBUG IA: Para a busca '{query_original}', a IA retornou -> {dados_ia}")
    print("-----------------------------------------")

    if not dados_ia.get("is_suplemento"):
        contexto = {"dados": [], "query": query_original, "erro": "Sua busca não parece ser sobre suplementos."}
        return render(request, "resultados.html", contexto)

    # --- ETAPA 2: CONSTRUÇÃO DA CONSULTA NO FIRESTORE ---
    db = firestore.client()
    consulta_firestore = db.collection("suplementos")

    tags = dados_ia.get("tags_de_busca", [])
    if tags:
        for tag in tags:
            # DEBUG 2: Vamos ver qual filtro está sendo montado
            campo_de_busca = f'tags_de_busca.tag_{tag}'
            print(f"DEBUG Firestore: Adicionando filtro -> .where('{campo_de_busca}', '==', True)")
            consulta_firestore = consulta_firestore.where(field_path=campo_de_busca, op_string='==', value=True)

    # ... (lógica para filtros de preço, etc. que você pode adicionar depois) ...

    # --- ETAPA 3: EXECUÇÃO E EXIBIÇÃO ---
    print("DEBUG Firestore: Executando a consulta...")
    docs = consulta_firestore.stream()
    
    count = 0
    for suplemento_doc in docs:
        count += 1
        dados_suplemento = suplemento_doc.to_dict()
        dados_suplemento['id'] = suplemento_doc.id
        lista_de_suplementos.append(dados_suplemento)
    
    print(f"DEBUG Firestore: Consulta concluída. {count} documentos encontrados.")
    print("-----------------------------------------")
            
    contexto = {
        "dados": lista_de_suplementos,
        "query": query_original
    }
    return render(request, "resultados.html", contexto)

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