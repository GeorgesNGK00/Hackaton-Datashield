from django.contrib.auth import views as auth
from django.urls import path
from core import views

urlpatterns = [
    path("", views.accueil),
    path("connexion/", auth.LoginView.as_view(template_name="connexion.html")),
    path("deconnexion/", auth.LogoutView.as_view()),
    path("verifier/", views.verifier),
    path("revoquer/<int:pk>/", views.revoquer),
]
