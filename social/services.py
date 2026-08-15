from fans.models import Fan
from .models import Comment


def _extract_comment_events(payload: dict):
    """Extrae eventos de comentarios de payloads comunes de Instagram Webhooks.

    Meta puede variar campos según el producto/configuración. Conservamos raw_payload
    para poder ajustar el parser sin perder eventos reales.
    """
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            if change.get("field") != "comments":
                continue

            from_user = value.get("from", {}) or {}
            comment_id = value.get("id") or value.get("comment_id")
            text = value.get("text", "")
            media = value.get("media", {}) or {}
            media_id = media.get("id", "")

            if comment_id:
                yield {
                    "comment_id": str(comment_id),
                    "text": text,
                    "media_id": str(media_id) if media_id else "",
                    "user_id": str(from_user.get("id") or from_user.get("username") or "unknown"),
                    "username": from_user.get("username", ""),
                    "display_name": from_user.get("name", ""),
                }


def persist_instagram_payload(payload: dict) -> list[Comment]:
    saved = []
    for event in _extract_comment_events(payload):
        fan, _ = Fan.objects.get_or_create(
            platform="instagram",
            platform_user_id=event["user_id"],
            defaults={
                "username": event["username"],
                "display_name": event["display_name"],
            },
        )
        dirty = False
        if event["username"] and fan.username != event["username"]:
            fan.username = event["username"]
            dirty = True
        if event["display_name"] and fan.display_name != event["display_name"]:
            fan.display_name = event["display_name"]
            dirty = True
        if dirty:
            fan.save(update_fields=["username", "display_name", "updated_at"])

        comment, _ = Comment.objects.get_or_create(
            platform_comment_id=event["comment_id"],
            defaults={
                "platform": "instagram",
                "media_id": event["media_id"],
                "fan": fan,
                "text": event["text"],
                "raw_payload": payload,
            },
        )
        saved.append(comment)
    return saved
