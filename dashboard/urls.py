from django.urls import path
from .views import data_deletion, generate_draft, home, privacy, terms

urlpatterns = [
    path("", home, name="home"),
    path("comments/<int:comment_id>/generate-draft/", generate_draft, name="generate-draft"),
    path("privacy/", privacy, name="privacy"),
    path("data-deletion/", data_deletion, name="data-deletion"),
    path("terms/", terms, name="terms"),
]
