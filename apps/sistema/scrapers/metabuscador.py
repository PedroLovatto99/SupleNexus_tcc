from ..models import Site, ProductResult
from .scrapers import search_max_titanium, search_growth, search_darklab, search_integralmedica
from firebase_admin import firestore
from uuid import uuid4
from firebase_admin.exceptions import FirebaseError
from celery import shared_task

CATEGORIAS_DE_BUSCA = [
    "creatina",
    "whey protein",
    "termogenico",
    "pre treino",
]

SCRAPER_FUNCTIONS = {
    'maxtitanium': search_max_titanium,
    'growth': search_growth,
    'darklab': search_darklab,
    'integralmedica': search_integralmedica
}

def salvar_dados_no_banco_local(dados_coletados, scraper_key, query):
    try:
        site_obj = Site.objects.get(scraper_key=scraper_key)
        count = 0
        print("##################### 2° VERIFICAÇÃO   ##########################")
        for produto_data in dados_coletados:
            
            preco_texto = produto_data.get('price')
            preco_final = 0.0 

            if preco_texto:
                try:
                    preco_final = float(preco_texto.replace('R$', '').replace(',', '.').strip())
                except (ValueError, AttributeError):
                    print(f"Aviso: Preço inválido ('{preco_texto}') encontrado. Usando R$0.00.")
                    preco_final = 0.0
            
            ProductResult.objects.update_or_create(
                site=site_obj,
                title=produto_data.get('name'),
                defaults={
                    'price': preco_final,
                    'query': query,
                    'link': produto_data.get('link'),
                    'image_url': produto_data.get('image_url'),
                }
            )
            count += 1
            print("##################### 3° VERIFICAÇÃO   ##########################")
        print(f"-> Sucesso! {count} produtos de '{scraper_key}' para a busca '{query}' foram salvos/atualizados.")

        salvar_no_firebase(dados_coletados, scraper_key)

    except Site.DoesNotExist:
        print(f"ERRO: Site com a chave '{scraper_key}' não encontrado.")
    except Exception as e:
        print(f"ERRO ao salvar dados para '{scraper_key}': {e}")


def processo_sites(scraper_key):

    print(f"\n--- INICIANDO PROCESSAMENTO PARA O SITE: {scraper_key.upper()} ---")
    print("##################### 1° VERIFICAÇÃO   ##########################")
    
    search_function = SCRAPER_FUNCTIONS.get(scraper_key)
    
    for categoria in CATEGORIAS_DE_BUSCA:
        dados = search_function(categoria)
        
        if dados:
            salvar_dados_no_banco_local(dados, scraper_key, categoria)


def salvar_no_firebase(dados_coletados, scraper_key):
    try:
        db = firestore.client()
        
        for produto_data in dados_coletados:
            nome_do_produto = produto_data.get('name', '')
            titulo_limpo = produto_data.get('name', '').lower().replace(' ', '-')[:100]
            doc_id = f"{scraper_key}-{titulo_limpo}"
            preco_texto = produto_data.get('price')
            preco_final = 0.0 # Valor padrão

            if preco_texto: # Só executa se o preço existir
                try:
                    preco_final = float(preco_texto.replace('R$', '').replace(',', '.').strip())
                except (ValueError, AttributeError):
                    preco_final = 0.0

            tags_mapa = {f'tag_{palavra}': True for palavra in nome_do_produto.lower().split()}

            dados_para_firestore = {
                'nome': produto_data.get('name'),
                'preco': preco_final, # Usa a variável segura
                'link': produto_data.get('link'),
                'imagem_url': produto_data.get('image_url'),
                'loja_key': scraper_key,
                'atualizado_em': firestore.SERVER_TIMESTAMP,
                'tags_de_busca': tags_mapa
            }
            db.collection("suplementos").document(doc_id).set(dados_para_firestore)
            
        print(f"-> Sucesso! {len(dados_coletados)} produtos de '{scraper_key}' sincronizados com o Firestore.")
        print("##################### 4° VERIFICAÇÃO   ##########################")

    except FirebaseError as fe:
        print(f"ERRO ao salvar no Firestore para '{scraper_key}': {fe}")
    except Exception as e:
        print(f"ERRO inesperado no Firestore para '{scraper_key}': {e}")
        