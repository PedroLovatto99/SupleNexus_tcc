import google.generativeai as genai
import json
from django.conf import settings
from .contexto import SUPPLEMENT_CONTEXT 


try:
    genai.configure(api_key=settings.GEMINI_KEY)
except AttributeError:
    print("AVISO: GEMINI_API_KEY não encontrada no settings.py")

def analyze_user_query(text_input: str) -> dict:
    """
    Analisa a busca do usuário usando o Gemini e o contexto de suplementos,
    retornando um JSON estruturado.
    """
    # Use um modelo atual, como o gemini-1.5-flash
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
    
    # Inicia o chat já com o contexto (instruções)
    chat = model.start_chat(history=[{"role": "user", "parts": [SUPPLEMENT_CONTEXT]}])
    
    # Envia a pergunta do usuário
    response = chat.send_message(text_input)

    try:
        # Tenta extrair o JSON da resposta da IA
        json_str = response.text.strip().replace("```json", "").replace("```", "")
        parsed_data = json.loads(json_str)
        return parsed_data
    except (json.JSONDecodeError, AttributeError) as e:
        print(f"Erro ao decodificar a resposta da IA: {e}")
        # Retorna um objeto de falha padrão se a IA não responder corretamente
        return {"is_suplemento": False}