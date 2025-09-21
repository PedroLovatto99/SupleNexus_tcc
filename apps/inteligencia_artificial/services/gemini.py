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
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        chat = model.start_chat(history=[{"role": "user", "parts": [SUPPLEMENT_CONTEXT]}])
        response = chat.send_message(text_input)
        json_str = response.text.strip().replace("```json", "").replace("```", "")
        parsed_data = json.loads(json_str)
        return parsed_data
    except Exception as e:
        print(f"Erro ao decodificar ou comunicar com a IA: {e}")
        return {"is_suplemento": False}
