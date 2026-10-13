import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai

# 1. Configuración inicial
app = FastAPI(  
    title="PMR-Studio - Extractor de Datos a JSON", 
    description="API para estructurar texto desordenado usando IA"
)

# 2. Configurar la API de Gemini (Reemplazá con tu clave de Google AI Studio)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# Usamos el modelo Flash que es rapidísimo y barato (ideal para este volumen)
model = genai.GenerativeModel('gemini-1.5-flash')

# 3. Definir qué datos va a recibir nuestra API
class TextPayload(BaseModel):
    texto_sucio: str

# 4. El Endpoint (La ruta que van a llamar los clientes)
@app.post("/extraer")
async def estructurar_texto(payload: TextPayload):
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
            # Si Gemini se equivoca y manda texto plano, lo encapsulamos para que la API no falle
            resultado_json = {"error_parseo": "No se pudo formatear", "texto_crudo": response.text}

        return resultado_json
        
    except Exception as e:
        # Manejo de errores profesional
        raise HTTPException(status_code=500, detail=str(e))