from rest_framework import generics, mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .filters import filtrar_filmes
from .models import Favorito, Filme
from .serializers import (
    CadastroUsuarioSerializer,
    FavoritoSerializer,
    FilmeSerializer,
    LoginSerializer,
)
from .services import adicionar_favorito, mapa_favoritos_do_usuario


class CadastroUsuarioView(generics.CreateAPIView):
    """POST /api/cadastro/ - cria um novo usuário (não exige login)."""

    serializer_class = CadastroUsuarioSerializer
    permission_classes = [AllowAny]
    authentication_classes = []


class LoginView(generics.GenericAPIView):
    """POST /api/login/ - autentica com usuário ou e-mail e devolve tokens JWT."""

    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class FilmeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/filmes/        - lista os filmes (aceita ?busca= e ?genero=)
    GET /api/filmes/{id}/   - detalhes de um filme
    GET /api/filmes/generos/ - lista de gêneros disponíveis
    """

    serializer_class = FilmeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return filtrar_filmes(Filme.objects.all(), self.request.query_params)

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        contexto["mapa_favoritos"] = mapa_favoritos_do_usuario(self.request.user)
        return contexto

    @action(detail=False, methods=["get"])
    def generos(self, request):
        generos = (
            Filme.objects.order_by("genero").values_list("genero", flat=True).distinct()
        )
        return Response(list(generos))


class FavoritoViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """
    GET    /api/favoritos/      - favoritos do usuário logado
    POST   /api/favoritos/      - adiciona {"filme_id": X} aos favoritos
    DELETE /api/favoritos/{id}/ - remove um favorito do usuário logado
    """

    serializer_class = FavoritoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Cada usuário só enxerga (e só pode remover) os próprios favoritos
        return Favorito.objects.filter(usuario=self.request.user).select_related("filme")

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        contexto["mapa_favoritos"] = mapa_favoritos_do_usuario(self.request.user)
        return contexto

    def perform_create(self, serializer):
        # O usuário vem do token JWT, nunca de um ID enviado pelo frontend
        favorito = adicionar_favorito(
            usuario=self.request.user, filme=serializer.validated_data["filme"]
        )
        serializer.instance = favorito
        serializer.context["mapa_favoritos"] = {favorito.filme_id: favorito.id}
