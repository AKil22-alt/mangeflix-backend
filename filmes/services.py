"""
Regras de negócio dos favoritos, separadas das views.
"""

from rest_framework.exceptions import ValidationError

from .models import Favorito


def mapa_favoritos_do_usuario(usuario):
    """Retorna {filme_id: favorito_id} com os favoritos do usuário logado."""
    if not usuario or not usuario.is_authenticated:
        return {}
    return dict(
        Favorito.objects.filter(usuario=usuario).values_list("filme_id", "id")
    )


def adicionar_favorito(usuario, filme):
    """Adiciona o filme aos favoritos do usuário, sem permitir duplicidade."""
    if Favorito.objects.filter(usuario=usuario, filme=filme).exists():
        raise ValidationError({"filme_id": "Este filme já está nos seus favoritos."})
    return Favorito.objects.create(usuario=usuario, filme=filme)
