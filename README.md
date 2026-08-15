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

### Entorno virtual externo en Linux

Si el código está en `tavata_ai_mvp/` y el entorno virtual `venv/` está un
nivel por encima, usa estos comandos desde la carpeta del proyecto:

```bash
cd /home/tvt/MEGA/GIT/ART/tavata_ai_mvp/tavata_ai_mvp

# Solo la primera vez: crear e instalar el entorno virtual.
python3 -m venv ../venv
source ../venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

python3 manage.py migrate
python3 manage.py createsuperuser
```

En las siguientes sesiones, basta con activar el entorno y arrancar Django:

```bash
cd /home/tvt/MEGA/GIT/ART/tavata_ai_mvp/tavata_ai_mvp
source ../venv/bin/activate
python3 manage.py runserver
```

### Hacer accesible el webhook con ngrok

Meta no puede acceder a `127.0.0.1`, porque es una dirección privada de tu
ordenador. Para las pruebas, ngrok crea una URL pública temporal con HTTPS.

1. En la terminal donde vas a ejecutar Django, configura un token de prueba y
   permite el dominio temporal de ngrok:

   ```bash
   export META_VERIFY_TOKEN='elige-un-token-largo-y-secreto'
   export DJANGO_ALLOWED_HOSTS='127.0.0.1,localhost,tu-subdominio.ngrok-free.dev'
   python3 manage.py runserver
   ```

2. En otra terminal, abre el túnel:

   ```bash
   ngrok http 8000
   ```

3. Copia la URL HTTPS que muestra ngrok, por ejemplo
   `https://tu-subdominio.ngrok-free.dev`. El webhook público será:

   ```text
   https://tu-subdominio.ngrok-free.dev/webhooks/meta/instagram/
   ```

4. Si ngrok te entrega una URL distinta al reiniciarlo, cambia el dominio en
   `DJANGO_ALLOWED_HOSTS` y reinicia Django. Mantén abiertas las terminales de
   Django y ngrok durante toda la prueba.

### Preparar la verificación de Meta

En la configuración de Webhooks de la aplicación de Meta, usa como **Callback
URL** la URL pública terminada en `/webhooks/meta/instagram/` y como **Verify
token** exactamente el mismo valor de `META_VERIFY_TOKEN`.

Antes de configurarlo en Meta, puedes comprobar la verificación en local:

```bash
curl 'http://127.0.0.1:8000/webhooks/meta/instagram/?hub.mode=subscribe&hub.verify_token=elige-un-token-largo-y-secreto&hub.challenge=12345'
```

Debe devolver `12345`. No subas el token ni el `META_APP_SECRET` a GitHub.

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

### Respuestas locales con Llama (sin créditos de OpenAI)

El proyecto puede generar **borradores** con un modelo local administrado por
Ollama. No publica nada en Instagram automáticamente: siempre debes revisar el
texto en el panel antes de enviarlo.

En `.env` se usa esta configuración:

```text
USAR_LLAMA_SINO_OPENAI=yes
LLAMA_BASE_URL=http://127.0.0.1:11434
LLAMA_MODEL=llama3.2
```

Antes de iniciar Django, abre otra terminal y arranca Ollama:

```bash
ollama serve
```

En una tercera terminal puedes comprobar los modelos que ya tienes descargados:

```bash
ollama list
```

Si el nombre mostrado no es `llama3.2`, copia ese nombre en `LLAMA_MODEL`.
Para descargar el modelo inicial, si aún no tienes ninguno, usa una vez:

```bash
ollama pull llama3.2
```

Después inicia Django, entra en el panel con tu superusuario y, debajo de cada
comentario, pulsa **Generar borrador con Llama**. Si Ollama está apagado, el
panel mostrará el motivo y no se guardará ninguna respuesta falsa.

Para desarrollo local, copia o completa el archivo `.env` del proyecto. Django
lo carga automáticamente al arrancar. `.env` está incluido en `.gitignore`: no
lo subas nunca a GitHub ni compartas sus secretos.

### Suscribir una cuenta profesional de Instagram

La app y la cuenta profesional se suscriben por separado. Después de generar
un token con los permisos de comentarios, añade estos valores solo a `.env`:

```text
INSTAGRAM_USER_ID=identificador-numerico-de-la-cuenta
INSTAGRAM_USER_ACCESS_TOKEN=token-de-acceso-de-instagram
INSTAGRAM_API_VERSION=v26.0
```

Después suscribe únicamente comentarios con:

```bash
python3 manage.py subscribe_instagram_webhooks --fields comments
```

El comando no imprime el token y muestra la respuesta de Meta si falta un
permiso o la cuenta no está autorizada.

### Enlaces públicos para Meta

La aplicación incluye una política de privacidad y unas instrucciones para la
eliminación de datos. Cuando el servidor esté expuesto por HTTPS, configúralas
en Meta con estas rutas:

```text
https://tu-dominio.example/privacy/
https://tu-dominio.example/data-deletion/
https://tu-dominio.example/terms/
```

En desarrollo se pueden comprobar mediante la URL temporal de ngrok. Antes de
publicar, define `PRIVACY_CONTROLLER_NAME` y `PRIVACY_CONTACT_EMAIL` en `.env`
con los datos que se mostrarán públicamente.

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
