from django.shortcuts import render
from social.models import Comment


def home(request):
    comments = Comment.objects.select_related("fan").order_by("-created_at")[:50]
    return render(request, "dashboard/home.html", {"comments": comments})
