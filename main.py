import os
import json
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
import google.generativeai as genai

# 1. Configuración inicial
app = FastAPI(  
    title="PMR-Studio - Extractor de Datos a JSON", 
    description="API para estructurar texto desordenado usando IA"
)

# 2. Configurar la API de Gemini 
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Usamos el modelo Flash que es rapidísimo y barato
model = genai.GenerativeModel('gemini-1.5-flash')

# 3. Definir qué datos va a recibir nuestra API
class TextPayload(BaseModel):
    texto_sucio: str

# 4. El Endpoint (Ahora con seguridad de RapidAPI)
@app.post("/extraer")
async def estructurar_texto(
    payload: TextPayload,
    x_rapidapi_proxy_secret: str = Header(None) # FastAPI busca esta clave oculta
):
    # --- BLOQUE DE SEGURIDAD ---
    secreto_real = os.getenv("RAPIDAPI_SECRET")
    
    # Si la petición no trae la clave, o es incorrecta, bloqueamos el acceso
    if not secreto_real or x_rapidapi_proxy_secret != secreto_real:
        raise HTTPException(
            status_code=403, 
            detail="Acceso denegado. Debes consumir esta API a través de RapidAPI.com"
        )
    # ---------------------------

    try:
        # Tu propiedad intelectual: el prompt oculto
        prompt = f"""
        Actúa como un extractor de datos profesional. Analiza el siguiente texto y extrae la información clave.
        Devuelve ÚNICAMENTE un objeto JSON válido con las siguientes claves exactas:
        "nombre", "fecha", "monto_estimado" (si no hay, pon 0), y "resumen_corto" (máximo 15 palabras).
        No incluyas markdown (como ```json) ni texto de saludo, solo las llaves de apertura y cierre.
        
        Texto a analizar: {payload.texto_sucio}
        """
        
        # Llamar a Gemini
        response = model.generate_content(prompt)
        
        # Forzamos que la respuesta se convierta en un JSON real antes de devolverla
        try:
            resultado_json = json.loads(response.text.strip())
        except Exception:
            # Si Gemini se equivoca y manda texto plano, lo encapsulamos
            resultado_json = {"error_parseo": "No se pudo formatear", "texto_crudo": response.text}

        return resultado_json
        
    except Exception as e:
        # Manejo de errores profesional
        raise HTTPException(status_code=500, detail=str(e))