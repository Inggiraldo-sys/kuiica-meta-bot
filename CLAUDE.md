# Proyecto: Meta Bot Kuiica

## Descripción
Bot de WhatsApp Business para Kuiica S.A.S. construido con **FastAPI + Google Gemini**.
Responde mensajes de WhatsApp automáticamente usando IA.

**Repo GitHub:** https://github.com/Inggiraldo-sys/kuiica-meta-bot
**Estado:** ⚠️ Instagram DMs bloqueados — pendiente verificación Meta Business (enviado 2026-05-06)

---

## Acceso al VPS (servidor donde corre el bot)

- **IP:** 46.224.223.222
- **Usuario:** juan (sudo sin contraseña)
- **Llave SSH:** `C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\vega-hetzner`
- **Ruta en servidor:** `/var/www/meta_bot/`

```powershell
# Conectarse:
ssh -i "C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\vega-hetzner" juan@46.224.223.222
```

---

## Estructura del proyecto

```
Meta Bot Kuiica/
    main.py              <- FastAPI app, endpoints /webhook (GET verify + POST mensajes)
    gemini_service.py    <- Llamadas a la API de Gemini para generar respuestas
    requirements.txt     <- Dependencias Python
    .env                 <- Credenciales (NO versionado) — ver sección Variables de entorno
    venv/                <- Entorno virtual (NO versionado)
```

---

## Variables de entorno (.env)

El archivo `.env` NO está en el repo. Existe en `/var/www/meta_bot/.env` en el VPS.
Contiene:

```
META_VERIFY_TOKEN=...       # Token de verificación del webhook de Meta
META_ACCESS_TOKEN=...       # Token de acceso de WhatsApp Business
META_IG_ACCESS_TOKEN=...    # Token de Instagram (pendiente verificación)
META_PHONE_ID=...           # ID del número de teléfono de WhatsApp Business
GEMINI_API_KEY=...          # API Key de Google Gemini
```

---

## Cómo corre en el VPS

El bot corre como servicio systemd:

```bash
# Ver estado:
sudo systemctl status meta_bot

# Reiniciar tras cambios:
sudo systemctl restart meta_bot

# Ver logs en tiempo real:
sudo journalctl -u meta_bot -f
```

Nginx actúa como reverse proxy y redirige `/webhook` al puerto 8000 del bot.
Rate limiting activo: 30 requests/minuto por IP en `/webhook`.

---

## Cómo hacer deploy de cambios

```powershell
# 1. Copiar archivos modificados al VPS:
scp -i "C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\vega-hetzner" `
    main.py gemini_service.py requirements.txt `
    juan@46.224.223.222:/var/www/meta_bot/

# 2. Reiniciar el servicio en el VPS:
ssh -i "C:\Users\jggv2\OneDrive\Escritorio\Claude\Vega Lyrae\vega-hetzner" `
    juan@46.224.223.222 "sudo systemctl restart meta_bot"
```

---

## Flujo de trabajo recomendado

1. `git pull` antes de empezar
2. Hacer cambios en `main.py` o `gemini_service.py`
3. Probar localmente: `uvicorn main:app --reload`
4. Deploy al VPS (ver arriba)
5. `git add`, `git commit`, `git push`

---

## Estado (mayo 2026)

- ✅ Webhook de WhatsApp activo y respondiendo
- ✅ Integración con Gemini funcionando
- ✅ Rate limiting en Nginx
- ✅ Backup semanal automático
- ⚠️ Instagram DMs: bloqueados por Meta hasta completar verificación de negocio
- 🔲 Pendiente: activar respuestas de Instagram cuando Meta apruebe
