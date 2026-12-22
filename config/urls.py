from django.contrib.auth import views as auth
from django.urls import path
from core import urgence, views
from core.connexion import Formulaire

urlpatterns = [
    path("", views.accueil),
    path("connexion/", auth.LoginView.as_view(template_name="connexion.html",
                                             authentication_form=Formulaire)),
    path("deconnexion/", auth.LogoutView.as_view()),
    path("urgence/", urgence.demander),
    path("urgence/<int:pk>/", urgence.dossier),
    path("urgence/<int:pk>/revue/", urgence.revue),
    path("verifier/", views.verifier),
    path("revoquer/<int:pk>/", views.revoquer),
]
