import os
import httpx
from fastapi import FastAPI, Request, HTTPException, Response
from dotenv import load_dotenv

# Cargar variables de entorno desde la carpeta del bot (ANTES de importar el servicio)
base_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base_dir, ".env"))

# Importar el servicio de Gemini que creamos
from gemini_service import generate_response

app = FastAPI(title="Meta Gemini Bot Webhook")

# Credenciales de Meta desde el archivo .env
META_VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN")
META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
META_IG_ACCESS_TOKEN = os.getenv("META_IG_ACCESS_TOKEN")
META_PHONE_ID = os.getenv("META_PHONE_ID")

# Endpoint base
@app.get("/")
def read_root():
    return {"status": "El Webhook está corriendo y activo."}

@app.post("/delete")
async def data_deletion(request: Request):
    return {"url": "https://kuiica.com/datos.html", "confirmation_code": "kuiica_deletion_ok"}

# =======================================================================
# 1. ENDPOINT DE VERIFICACIÓN (GET)
# Meta enviará una petición GET aquí cuando configures el Webhook
# =======================================================================
@app.get("/webhook")
async def verify_webhook(request: Request):
    """
    Este endpoint es usado por Meta para verificar que somos los dueños de este webhook.
    """
    # Meta envía estos parámetros en la query string
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode and token:
        # Comprobamos que el token coincida con el que pusimos en nuestro .env
        if mode == "subscribe" and token == META_VERIFY_TOKEN:
            print("WEBHOOK_VERIFIED")
            # Tenemos que devolver el challenge como texto plano, tal cual nos llegó
            return Response(content=challenge, media_type="text/plain")
        else:
            # Si el token no coincide, devolvemos un 403 Forbidden
            raise HTTPException(status_code=403, detail="Verification token mismatch")
    
    raise HTTPException(status_code=400, detail="Bad Request")

# =======================================================================
# 2. ENDPOINT DE RECEPCIÓN DE MENSAJES (POST)
# Aquí es donde Meta envía los mensajes que los usuarios nos escriben
# =======================================================================
@app.post("/webhook")
async def receive_webhook(request: Request):
    """
    Este endpoint recibe los eventos (mensajes) desde WhatsApp/Messenger.
    """
    try:
        body = await request.json()
        print(f"Evento recibido: {body}")

        # Verificamos que sea un evento de la plataforma esperada (Messenger o Instagram)
        platform = body.get("object")
        if platform in ["page", "instagram"]:
            for entry in body.get("entry", []):
                # En Messenger/Instagram, los eventos vienen dentro de 'messaging'
                for event in entry.get("messaging", []):
                    # Verificamos si hay un mensaje de texto
                    if "message" in event and "text" in event["message"]:
                        sender_id = event["sender"]["id"]
                        message_text = event["message"]["text"]
                        
                        platform_name = "Instagram" if platform == "instagram" else "Messenger"
                        print(f"[{platform_name}] Mensaje recibido de {sender_id}: {message_text}")

                        await process_and_reply(sender_id, message_text, platform)

        # Devolvemos un 200 OK para que Meta sepa que recibimos el evento
        return {"status": "ok"}

    except Exception as e:
        print(f"Error procesando el webhook: {e}")
        return {"status": "error"}

async def process_and_reply(recipient_id: str, incoming_message: str, platform: str = "page"):
    gemini_reply = await generate_response(recipient_id, incoming_message)
    print(f"Respuesta generada por Gemini: {gemini_reply}")

    if platform == "instagram":
        meta_url = "https://graph.facebook.com/v19.0/17841448965331608/messages"
        token = META_IG_ACCESS_TOKEN
    else:
        meta_url = "https://graph.facebook.com/v19.0/me/messages"
        token = META_ACCESS_TOKEN

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "recipient": {
            "id": recipient_id
        },
        "message": {
            "text": gemini_reply
        }
    }
    
    # Hacemos la petición POST a Meta
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(meta_url, headers=headers, json=payload)
            if response.status_code == 200:
                print(f"Mensaje enviado con éxito a {recipient_id}")
            else:
                print(f"Error enviando mensaje: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Excepción al enviar mensaje a Meta: {e}")

# Para ejecutar: uvicorn main:app --reload
