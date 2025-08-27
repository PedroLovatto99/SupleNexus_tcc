from django.shortcuts import render
from firebase_admin import firestore
from uuid import uuid4


def teste_template(request):
    db = firestore.client()
    lista_de_suplementos = []
    todos_os_suplementos = db.collection("suplementos").stream()
    
    for suplemento_doc in todos_os_suplementos:
        dados_suplemento = suplemento_doc.to_dict()
        
        dados_suplemento['id'] = suplemento_doc.id
        
        lista_de_suplementos.append(dados_suplemento)
        
    return render(request, "index.html", {"dados": lista_de_suplementos})