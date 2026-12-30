from django.contrib.auth.models import User
from django.db import models

class Perfil(models.Model):
    usuario = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name="perfil"
    )
    
    foto =  models.ImageField(
        upload_to="fotos/", 
        blank=True, 
        null=True
    )
