from ..models import Site, ProductResult
from .scrapers import search_max_titanium, search_growth, search_darklab, search_integralmedica
from firebase_admin import firestore
from uuid import uuid4
from firebase_admin.exceptions import FirebaseError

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
        for produto_data in dados_coletados:
            ProductResult.objects.create(
                site=site_obj,
                title=produto_data.get('name'),
                price=float(produto_data.get('price', '0').replace('R$', '').replace(',', '.').strip()),
                link=produto_data.get('link'),
                imagem=produto_data.get('image_url'),
                query=query,
            )
            count += 1
        print(f"Sucesso! {count} produtos de '{scraper_key}' salvos no banco de dados.")

        salvar_no_firebase(dados_coletados, scraper_key)
        

    except Site.DoesNotExist:
        print(f"ERRO: Site com a chave '{scraper_key}' não encontrado no banco. Não foi possível salvar.")
    except Exception as e:
        print(f"ERRO ao salvar dados para '{scraper_key}': {e}")


def processo_sites(scraper_key):

    print(f"\n--- INICIANDO PROCESSAMENTO PARA O SITE: {scraper_key.upper()} ---")
    
    search_function = SCRAPER_FUNCTIONS.get(scraper_key)
    
    for categoria in CATEGORIAS_DE_BUSCA:
        dados = search_function(categoria)
        
        if dados:
            salvar_dados_no_banco_local(dados, scraper_key, categoria)


def salvar_no_firebase(dados_coletados, scraper_key):
    try:
        db = firestore.client()
        
        for produto_data in dados_coletados:

            titulo_limpo = produto_data.get('name', '').lower().replace(' ', '-')[:100]
            doc_id = f"{scraper_key}-{titulo_limpo}"

            dados_para_firestore = {
                'nome': produto_data.get('name'),
                'preco': float(produto_data.get('price', '0').replace('R$', '').replace(',', '.').strip()),
                'link': produto_data.get('link'),
                'imagem_url': produto_data.get('image_url'),
                'loja_key': scraper_key,
                'atualizado_em': firestore.SERVER_TIMESTAMP,
            }

            db.collection("suplementos").document(doc_id).set(dados_para_firestore)
            
        print(f"Sucesso! {len(dados_coletados)} produtos de '{scraper_key}' sincronizados com o Firestore.")

    except FirebaseError as fe:
        print(f"ERRO ao salvar no Firestore para '{scraper_key}': {fe}")
    except Exception as e:
        print(f"ERRO inesperado no Firestore para '{scraper_key}': {e}")
        

# aqui que iria as annotations do celery 
def rodar_processos_max():
    processo_sites('maxtitanium')

def rodar_processo_growth():
    processo_sites('growth')

def rodar_processo_darklab():
    processo_sites('darklab')

def rodar_processo_integralmedica():
    processo_sites('integralmedica')



