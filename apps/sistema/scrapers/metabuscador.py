from ..models import Site, ProductResult, Alerta
from .scrapers import *
from firebase_admin import firestore
from firebase_admin.exceptions import FirebaseError
from unidecode import unidecode
import re
from ..models import Alerta
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags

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
    'integralmedica': search_integralmedica,
    'dux': search_dux,
    'soldiers': search_soldiers,
    'blackskull': search_blackskull,
    #'nutrify': search_nutrify
}

PALAVRAS_CHAVE_EXCLUIR = {
    'coqueteleira', 'shaker', 'squeeze',
    'camiseta', 'camisa', 'regata', 'top', 'shorts', 'calca', 'moletom', 'jaqueta', 'bone',
    'toalha', 'luva', 'cinto', 'strap',
    'galão', 'galao', 'porta-capsula', 'porta capsula',
    'brinde', 'amostra', 'gratis', 'combo', 'kit' 
}

def salvar_dados_no_banco_local(dados_coletados, scraper_key, query):
    try:
        site_obj = Site.objects.get(scraper_key=scraper_key)
        count = 0
        count_filtrados = 0

        print("##################### 2° VERIFICAÇÃO   ##########################")
        for produto_data in dados_coletados:
            nome_do_produto = produto_data.get('name')
            if not nome_do_produto:
                continue

            nome_normalizado = unidecode(nome_do_produto.lower())
            
            # Verifica se alguma palavra-chave de exclusão está no nome do produto
            if any(palavra in nome_normalizado for palavra in PALAVRAS_CHAVE_EXCLUIR):
                print(f"Info: Produto '{nome_do_produto}' filtrado por conter palavra-chave indesejada.")
                count_filtrados += 1
                continue # Pula para o próximo produto da lista
            
            preco_texto = produto_data.get('price')
            preco_final = 0.0 

            if preco_texto:
                try:
                    preco_final = float(preco_texto.replace('R$', '').replace(',', '.').strip())
                except (ValueError, AttributeError):
                    preco_final = 0.0
            
            if preco_final > 0:
                nome_do_produto = produto_data.get('name')
                tags_normalizadas = set()
                
                # --- NOVA LÓGICA DE TAGUEAMENTO INTELIGENTE ---
                # 1. Adiciona a tag da CATEGORIA que foi buscada
                query_lower = query.lower()
                if "termogenico" in query_lower:
                    tags_normalizadas.add("termogênico")
                if "pre treino" in query_lower:
                    tags_normalizadas.add("pré-treino")
                if "whey" in query_lower:
                    tags_normalizadas.add("whey")
                if "creatina" in query_lower:
                    tags_normalizadas.add("creatina")
                    
                # 2. Adiciona as palavras do nome do produto
                palavras_originais = nome_do_produto.lower().split()
                for palavra in palavras_originais:
                    palavra_limpa = unidecode(re.sub(r'[^\w\s-]', '', palavra))
                    if palavra_limpa:
                        tags_normalizadas.add(palavra_limpa)
                        if palavra_limpa.endswith('s') and len(palavra_limpa) > 1:
                            tags_normalizadas.add(palavra_limpa[:-1])
                # --- FIM DA NOVA LÓGICA ---

                produto_obj, criado = ProductResult.objects.update_or_create(
                    site=site_obj,
                    title=nome_do_produto,
                    defaults={
                        'price': preco_final,
                        'query': query,
                        'link': produto_data.get('link'),
                        'image_url': produto_data.get('image_url'),
                        'tags': list(tags_normalizadas), 
                    }
                )
                verificar_e_enviar_alertas(produto_obj)
                count += 1
            else:
                print(f"Info: Produto '{produto_data.get('name')}' ignorado por ter preço zerado.")

        print("##################### 3° VERIFICAÇÃO   ##########################")
        print(f"-> Sucesso! {count} produtos de '{scraper_key}' para a busca '{query}' foram salvos/atualizados.")
        salvar_no_firebase(dados_coletados, scraper_key, query) # Passando a query para a próxima função

    except Site.DoesNotExist:
        print(f"ERRO: Site com a chave '{scraper_key}' não encontrado.")
    except Exception as e:
        print(f"ERRO ao salvar dados para '{scraper_key}': {e}")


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


def salvar_no_firebase(dados_coletados, scraper_key, query): # Adicionada a query aqui
    try:
        db = firestore.client()
        count_synced = 0
        
        for produto_data in dados_coletados:
            nome_do_produto = produto_data.get('name')
            if not nome_do_produto:
                continue 

            preco_texto = produto_data.get('price')
            preco_final = 0.0
            if preco_texto:
                try:
                    preco_limpo = preco_texto.replace('R$', '').replace('.', '').replace(',', '.').strip()
                    preco_final = float(preco_limpo)
                except (ValueError, AttributeError):
                    preco_final = 0.0

            if preco_final > 0:
                tags_normalizadas = set()
                
                # --- NOVA LÓGICA DE TAGUEAMENTO INTELIGENTE (REPLICADA) ---
                query_lower = query.lower()
                if "termogenico" in query_lower:
                    tags_normalizadas.add("termogênico")
                if "pre treino" in query_lower:
                    tags_normalizadas.add("pré-treino")
                if "whey" in query_lower:
                    tags_normalizadas.add("whey")
                if "creatina" in query_lower:
                    tags_normalizadas.add("creatina")
                    
                palavras_originais = nome_do_produto.lower().split()
                for palavra in palavras_originais:
                    palavra_limpa = unidecode(re.sub(r'[^\w\s-]', '', palavra))
                    if palavra_limpa:
                        tags_normalizadas.add(palavra_limpa)
                        if palavra_limpa.endswith('s') and len(palavra_limpa) > 1:
                            tags_normalizadas.add(palavra_limpa[:-1])
                # --- FIM DA NOVA LÓGICA ---
                
                tags_mapa = {f'tag_{tag}': True for tag in tags_normalizadas}
                dados_para_firestore = {
                    'nome': nome_do_produto,
                    'preco': preco_final,
                    'link': produto_data.get('link'),
                    'imagem_url': produto_data.get('image_url'),
                    'loja_key': scraper_key,
                    'atualizado_em': firestore.SERVER_TIMESTAMP,
                    'tags_mapa_de_busca': tags_mapa,
                }
                titulo_para_id = nome_do_produto.lower().replace(' ', '-')[:100]
                doc_id = f"{scraper_key}-{titulo_para_id}"
                db.collection("suplementos").document(doc_id).set(dados_para_firestore)
                count_synced += 1
            
        print(f"-> Sucesso! {count_synced} produtos de '{scraper_key}' foram salvos/sincronizados com o Firestore.")
    except FirebaseError as fe:
        print(f"-> ERRO de Firebase ao sincronizar '{scraper_key}': {fe}")
    except Exception as e:
        print(f"-> ERRO inesperado ao sincronizar '{scraper_key}': {e}")


def verificar_e_enviar_alertas(produto_atualizado):
    """
    Verifica se existem alertas para um determinado produto cujo preço foi atingido
    e envia os e-mails de notificação. VERSÃO DE DEBUG.
    """
    print(f"\n--- INICIANDO VERIFICAÇÃO DE ALERTA PARA O PRODUTO ID: {produto_atualizado.id} ---")
    print(f"Produto: '{produto_atualizado.title}', Preço Atual: R$ {produto_atualizado.price}")

    alertas_para_enviar = Alerta.objects.filter(
        produto_alerta=produto_atualizado,
        preco_alerta__gte=produto_atualizado.price
    )

    if not alertas_para_enviar.exists():
        print("--- Nenhum alerta encontrado para este produto/preço. Finalizando verificação. ---")
        return

    print(f"--- Encontrados {alertas_para_enviar.count()} alertas de preço para este produto! ---")

    for alerta in alertas_para_enviar:
        usuario = alerta.usuario
        print(f"\nProcessando Alerta ID: {alerta.id} | Preço Desejado: R$ {alerta.preco_alerta}")
        print(f"Usuário do Alerta: {usuario.username} (ID: {usuario.id})")
        
        print(f"VERIFICANDO E-MAIL: O e-mail do usuário é '{usuario.email}' e o tipo é {type(usuario.email)}")

        if not usuario.email:
            print("!!! PROBLEMA: O campo de e-mail do usuário está vazio! Pulando envio para este alerta.")
            continue

        subject = f"Alerta de Preço Atingido: {produto_atualizado.title}"
        plain_message = f"""
Olá, {usuario.username}!

Ótima notícia! O produto que você está monitorando atingiu o preço desejado.

Produto: {produto_atualizado.title}
Preço Desejado: R$ {alerta.preco_alerta}
Preço Atual: R$ {produto_atualizado.price}

Aproveite a oferta acessando o link: {produto_atualizado.link}

Atenciosamente,
Equipe Suplenexus
"""

        try:
            print("Tentando chamar a função send_mail...")
            send_mail(
                subject,
                plain_message,
                None,
                [usuario.email],
                fail_silently=False,
            )
            print(f"SUCESSO! E-mail de alerta enviado para {usuario.email}")
            
            alerta.delete()
            print(f"Alerta ID: {alerta.id} foi deletado com sucesso.")

        except Exception as e:
            print(f"\n!!!!!! ERRO CRÍTICO AO ENVIAR E-MAIL !!!!!!")
            print(f"Destinatário: {usuario.email}")
            print(f"Tipo de Exceção: {type(e).__name__}")
            print(f"Mensagem da Exceção: {e}")
            print("O alerta NÃO foi deletado para que se possa tentar novamente.")
            print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n")