from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from ai_engine.service import ReplyGenerationError, generate_reply
from social.models import Comment, Response


def home(request):
    comments = (
        Comment.objects.select_related("fan")
        .prefetch_related(
            Prefetch(
                "responses",
                queryset=Response.objects.order_by("-generated_at"),
                to_attr="recent_responses",
            )
        )
        .order_by("-created_at")[:50]
    )
    return render(request, "dashboard/home.html", {"comments": comments})


@staff_member_required
def generate_draft(request, comment_id):
    if request.method != "POST":
        return redirect("home")

    comment = get_object_or_404(Comment.objects.select_related("fan"), pk=comment_id)
    try:
        draft = generate_reply(comment=comment, fan=comment.fan)
    except ReplyGenerationError as exc:
        comment.status = Comment.Status.ERROR
        comment.save(update_fields=["status"])
        messages.error(request, str(exc))
    else:
        Response.objects.create(
            comment=comment,
            text=draft.text,
            model_name=draft.model_name,
            risk_level=draft.risk_level,
        )
        comment.status = Comment.Status.DRAFTED
        comment.save(update_fields=["status"])
        messages.success(request, "Borrador generado con Llama. Revísalo antes de enviarlo.")
    return redirect("home")


def privacy(request):
    return render(request, "dashboard/privacy.html", _privacy_context())


def data_deletion(request):
    return render(request, "dashboard/data_deletion.html", _privacy_context())


def terms(request):
    return render(request, "dashboard/terms.html", _privacy_context())


def _privacy_context():
    return {
        "PRIVACY_CONTROLLER_NAME": settings.PRIVACY_CONTROLLER_NAME,
        "PRIVACY_CONTACT_EMAIL": settings.PRIVACY_CONTACT_EMAIL,
    }
