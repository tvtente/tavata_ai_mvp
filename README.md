# Tavata AI — MVP

MVP de automatización de respuestas para Instagram/Facebook.

## Objetivo de la semana 1

Conseguir el circuito:

`Comentario de Instagram -> Meta Webhook -> Django -> Base de datos -> Panel`

La IA queda deliberadamente fuera del circuito hasta validar que Meta y el almacenamiento funcionan bien.

## Requisitos

- Python compatible con Django 6.0
- pip / venv
- Para producción: PostgreSQL y HTTPS público

## Arranque local

```bash
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\\Scripts\\activate       # Windows PowerShell
pip install -r requirements.txt

export DJANGO_SECRET_KEY='dev-secret'
export META_VERIFY_TOKEN='elige-un-token-largo'

python manage.py makemigrations fans social
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abre:

- Panel: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/
- Webhook: http://127.0.0.1:8000/webhooks/meta/instagram/

## Probar el webhook sin Meta

Verificación GET:

```bash
curl 'http://127.0.0.1:8000/webhooks/meta/instagram/?hub.mode=subscribe&hub.verify_token=elige-un-token-largo&hub.challenge=12345'
```

Debe devolver `12345`.

Comentario simulado:

```bash
curl -X POST 'http://127.0.0.1:8000/webhooks/meta/instagram/' \
  -H 'Content-Type: application/json' \
  -d '{
    "entry": [{
      "changes": [{
        "field": "comments",
        "value": {
          "id": "comment-demo-001",
          "text": "Qué hermosa Tavata",
          "from": {"id": "fan-demo-1", "username": "demo_fan", "name": "Demo Fan"},
          "media": {"id": "media-demo-1"}
        }
      }]
    }]
  }'
```

Luego recarga `/` y debe aparecer el comentario.

## Variables importantes

- `META_VERIFY_TOKEN`: token inventado por nosotros y configurado también en Meta.
- `META_APP_SECRET`: secreto real de la app Meta. Si está configurado, se valida `X-Hub-Signature-256`.
- `OPENAI_API_KEY`: se usará en semana 2.

## Producción

Configura `DJANGO_DEBUG=False`, una clave `DJANGO_SECRET_KEY` larga y única, y
`DJANGO_ALLOWED_HOSTS` con el dominio público. Con `DEBUG=False`, el proyecto
activa por defecto HTTPS, cookies seguras y HSTS. Solo activa HSTS cuando el
dominio ya funcione siempre bajo HTTPS.

## Siguiente paso

1. Ejecutar localmente y probar el comentario simulado.
2. Crear/configurar la App de Meta.
3. Exponer el webhook por HTTPS (entorno de pruebas o servidor).
4. Suscribir eventos reales de comentarios.
5. Semana 2: OpenAI + reglas de Tavata + memoria por fan.
