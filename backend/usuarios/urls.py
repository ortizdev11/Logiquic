from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login, name="login"),
    path("registro/", views.registro, name="registro"),
    path("refresh/", views.refresh, name="refresh"),
    path("verificar-codigo/", views.verificarCodigo, name="verificar-codigo"),
    path("perfil/", views.enviadorPerfil, name="aqui se envian los datos del usuario")
]