import hashlib
import hmac
import json

from django.test import TestCase, override_settings
from django.urls import reverse

from fans.models import Fan
from social.models import Comment


def sample_payload():
    return {
        "entry": [
            {
                "changes": [
                    {
                        "field": "comments",
                        "value": {
                            "id": "comment-demo-001",
                            "text": "Qué hermosa Tavata",
                            "from": {
                                "id": "fan-demo-1",
                                "username": "demo_fan",
                                "name": "Demo Fan",
                            },
                            "media": {"id": "media-demo-1"},
                        },
                    }
                ]
            }
        ]
    }


class MetaInstagramWebhookTests(TestCase):
    def setUp(self):
        self.url = reverse("meta-instagram-webhook")

    @override_settings(META_VERIFY_TOKEN="test-token")
    def test_accepts_meta_verification(self):
        response = self.client.get(
            self.url,
            {
                "hub.mode": "subscribe",
                "hub.verify_token": "test-token",
                "hub.challenge": "challenge-123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"challenge-123")

    @override_settings(META_VERIFY_TOKEN="test-token")
    def test_rejects_invalid_verification_token(self):
        response = self.client.get(
            self.url,
            {"hub.mode": "subscribe", "hub.verify_token": "wrong", "hub.challenge": "x"},
        )

        self.assertEqual(response.status_code, 403)

    @override_settings(META_APP_SECRET="")
    def test_persists_comment_and_fan_once(self):
        body = json.dumps(sample_payload())

        response = self.client.post(self.url, data=body, content_type="application/json")
        duplicate_response = self.client.post(self.url, data=body, content_type="application/json")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True, "stored_comments": 1})
        self.assertEqual(duplicate_response.status_code, 200)
        self.assertEqual(Comment.objects.count(), 1)
        self.assertEqual(Fan.objects.count(), 1)

        comment = Comment.objects.get()
        self.assertEqual(comment.text, "Qué hermosa Tavata")
        self.assertEqual(comment.fan.username, "demo_fan")
        self.assertEqual(comment.media_id, "media-demo-1")

    @override_settings(META_APP_SECRET="app-secret")
    def test_requires_valid_signature_when_app_secret_is_configured(self):
        body = json.dumps(sample_payload()).encode("utf-8")
        signature = hmac.new(b"app-secret", body, hashlib.sha256).hexdigest()

        rejected = self.client.post(self.url, data=body, content_type="application/json")
        accepted = self.client.post(
            self.url,
            data=body,
            content_type="application/json",
            headers={"X-Hub-Signature-256": f"sha256={signature}"},
        )

        self.assertEqual(rejected.status_code, 403)
        self.assertEqual(accepted.status_code, 200)
