from django.conf import settings
from django.db import models


class Filme(models.Model):
    """Filme disponível no catálogo da MangeFlix."""

    titulo = models.CharField(max_length=150)
    sinopse = models.TextField()
    genero = models.CharField(max_length=60)
    ano_lancamento = models.PositiveIntegerField()
    # Aceita uma URL completa (https://...) ou um caminho de arquivo estático
    # do projeto (ex.: "posters/matrix.svg").
    imagem = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ["titulo"]

    def __str__(self):
        return f"{self.titulo} ({self.ano_lancamento})"


class Favorito(models.Model):
    """Relaciona um usuário a um filme que ele marcou como favorito."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favoritos",
    )
    filme = models.ForeignKey(
        Filme,
        on_delete=models.CASCADE,
        related_name="favoritos",
    )
    data_favoritado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_favoritado"]
        constraints = [
            # Impede que o mesmo usuário favorite o mesmo filme duas vezes
            models.UniqueConstraint(
                fields=["usuario", "filme"], name="favorito_unico_por_usuario"
            )
        ]

    def __str__(self):
        return f"{self.usuario} ♥ {self.filme.titulo}"
