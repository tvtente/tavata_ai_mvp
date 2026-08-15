import hashlib
import hmac
import json
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .services import persist_instagram_payload


def _valid_meta_signature(request) -> bool:
    if not settings.META_APP_SECRET:
        return True  # Solo desarrollo. En producción, configura META_APP_SECRET.
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not signature.startswith("sha256="):
        return False
    expected = hmac.new(
        settings.META_APP_SECRET.encode("utf-8"),
        request.body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(signature.removeprefix("sha256="), expected)


@csrf_exempt
def meta_instagram_webhook(request):
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")
        if mode == "subscribe" and token == settings.META_VERIFY_TOKEN:
            return HttpResponse(challenge or "", status=200)
        return HttpResponse("Verification failed", status=403)

    if request.method == "POST":
        if not _valid_meta_signature(request):
            return HttpResponse("Invalid signature", status=403)
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"ok": False, "error": "invalid_json"}, status=400)

        comments = persist_instagram_payload(payload)
        return JsonResponse({"ok": True, "stored_comments": len(comments)})

    return HttpResponse(status=405)
