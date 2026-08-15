from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from unittest.mock import patch

from ai_engine.service import GeneratedReply
from fans.models import Fan
from social.models import Comment, Response

class PublicInformationPagesTests(TestCase):
    def test_privacy_page_is_public(self):
        response = self.client.get(reverse("privacy"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Política de privacidad de Tavata AI")
        self.assertContains(response, "prodsc.com@gmail.com")

    def test_data_deletion_page_is_public(self):
        response = self.client.get(reverse("data-deletion"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Solicitud de eliminación de datos")

    def test_terms_page_is_public(self):
        response = self.client.get(reverse("terms"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Condiciones de uso de Tavata AI")


class DraftGenerationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="operator", password="safe-password", is_staff=True
        )
        fan = Fan.objects.create(platform_user_id="fan-1", username="fan")
        self.comment = Comment.objects.create(
            platform_comment_id="comment-1", fan=fan, text="Qué bonita Tavata"
        )

    @patch("dashboard.views.generate_reply")
    def test_staff_can_generate_a_llama_draft(self, mock_generate_reply):
        mock_generate_reply.return_value = GeneratedReply(
            text="¡Muchas gracias por tu cariño! 😊",
            model_name="llama3.2",
            risk_level="low",
        )
        self.client.force_login(self.user)

        response = self.client.post(reverse("generate-draft", args=[self.comment.id]))

        self.assertRedirects(response, reverse("home"))
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.status, Comment.Status.DRAFTED)
        draft = Response.objects.get(comment=self.comment)
        self.assertEqual(draft.text, "¡Muchas gracias por tu cariño! 😊")
        self.assertEqual(draft.model_name, "llama3.2")

    def test_non_staff_cannot_generate_a_draft(self):
        response = self.client.post(reverse("generate-draft", args=[self.comment.id]))

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Response.objects.count(), 0)
