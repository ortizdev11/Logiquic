from django.db import models
from django.conf import settings

# Create your models here.

#tabla de problemas:
class Problemas(models.Model):
    dificultad = models.CharField(max_length=20)
    contenido = models.JSONField()
    referenciaPython = models.TextField(default="")
    salidaTerminal = models.JSONField(default=list)
    creado = models.DateField(auto_now_add=True)

class ProgresoUsuario(models.Model):
    #Aqui se conecta la tabla ProgresoUsuario con Problemas
    usuario = models.ForeignKey( #aqui busca la app usuarios y su models creando su id_usuario 
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE #si se elimina el usuario se elimina todos sus registros
    )

    problema = models.ForeignKey( #se conecta esta tabla con la tabla problemas
        Problemas,
        on_delete=models.CASCADE
    )

    completada = models.BooleanField(default=False)

#aqui evicta muchos progresos de un solo usuario
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "problema"],
                name ="progreso_unico_por_usuario"
            )
        ]