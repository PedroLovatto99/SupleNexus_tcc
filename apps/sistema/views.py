from django.shortcuts import render
from firebase_admin import firestore
from google.cloud.firestore_v1.base_query import FieldFilter

def pagina_inicial(request):

    return render(request, "html/index.html")

def pagina_resultado(request):
    query = request.GET.get('q', '').strip()
    lista_de_suplementos = []

    if query:
        db = firestore.client()
        palavras_da_busca = query.lower().split()
        
        colecao_ref = db.collection("suplementos")
        
        for palavra in palavras_da_busca:
            
            # --- CORREÇÃO AQUI ---
            # Garanta que o nome do campo aqui ('tags_de_busca')
            # seja IGUAL ao nome do campo no seu Firestore.
            campo_de_busca = f'tags_de_busca.tag_{palavra}'
            
            colecao_ref = colecao_ref.where(field_path=campo_de_busca, op_string='==', value=True)
            
        docs = colecao_ref.stream()
        
        for suplemento_doc in docs:
            dados_suplemento = suplemento_doc.to_dict()
            dados_suplemento['id'] = suplemento_doc.id
            lista_de_suplementos.append(dados_suplemento)
            
    return render(request, "html/resultados.html", {"dados": lista_de_suplementos, "query": query})

def teste_template(request):
    db = firestore.client()
    lista_de_suplementos = []
    todos_os_suplementos = db.collection("suplementos").stream()
    
    for suplemento_doc in todos_os_suplementos:
        dados_suplemento = suplemento_doc.to_dict()
        
        dados_suplemento['id'] = suplemento_doc.id
        
        lista_de_suplementos.append(dados_suplemento)
        
    return render(request, "html/teste.html", {"dados": lista_de_suplementos})