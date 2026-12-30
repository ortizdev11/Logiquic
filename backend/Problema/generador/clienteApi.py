import os
from dotenv import load_dotenv
from google import genai

#aqui se crea el cliente, uno para toda la web que es el que envia el prompt a la ia en prompts.

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

cliente = None
if api_key and api_key.strip():
        cliente = genai.Client(api_key=api_key)