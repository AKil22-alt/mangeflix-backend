"""
Filtros simples do catálogo, aplicados a partir dos parâmetros da URL.

Exemplos:
    /api/filmes/?busca=matrix
    /api/filmes/?genero=Animação
"""

from django.db.models import Q


def filtrar_filmes(queryset, parametros):
    busca = parametros.get("busca", "").strip()
    genero = parametros.get("genero", "").strip()

    if busca:
        queryset = queryset.filter(Q(titulo__icontains=busca) | Q(sinopse__icontains=busca))
    if genero:
        queryset = queryset.filter(genero__iexact=genero)
    return queryset
