from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.templatetags.static import static
from rest_framework import exceptions, serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Favorito, Filme

Usuario = get_user_model()


class CadastroUsuarioSerializer(serializers.Serializer):
    """Valida e cria um novo usuário (modelo de autenticação nativo do Django)."""

    nome = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    senha = serializers.CharField(write_only=True, style={"input_type": "password"})
    confirmacao_senha = serializers.CharField(
        write_only=True, style={"input_type": "password"}
    )

    def validate_nome(self, valor):
        valor = valor.strip()
        if Usuario.objects.filter(username__iexact=valor).exists():
            raise serializers.ValidationError("Este nome de usuário já está em uso.")
        return valor

    def validate_email(self, valor):
        valor = valor.strip().lower()
        if Usuario.objects.filter(email__iexact=valor).exists():
            raise serializers.ValidationError("Este e-mail já está cadastrado.")
        return valor

    def validate(self, dados):
        if dados["senha"] != dados["confirmacao_senha"]:
            raise serializers.ValidationError(
                {"confirmacao_senha": "As senhas não conferem."}
            )
        usuario_temporario = Usuario(username=dados["nome"], email=dados["email"])
        validate_password(dados["senha"], user=usuario_temporario)
        return dados

    def create(self, dados_validados):
        return Usuario.objects.create_user(
            username=dados_validados["nome"],
            email=dados_validados["email"],
            password=dados_validados["senha"],
        )

    def to_representation(self, usuario):
        return {"id": usuario.id, "nome": usuario.username, "email": usuario.email}


class LoginSerializer(serializers.Serializer):
    """
    Login com JWT aceitando nome de usuário OU e-mail no campo "usuario".
    Retorna os tokens (access/refresh) e os dados básicos do usuário.
    """

    usuario = serializers.CharField()
    senha = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate(self, dados):
        identificador = dados["usuario"].strip()
        usuario_por_email = Usuario.objects.filter(email__iexact=identificador).first()
        username = usuario_por_email.username if usuario_por_email else identificador

        usuario = authenticate(
            request=self.context.get("request"),
            username=username,
            password=dados["senha"],
        )
        if usuario is None:
            raise exceptions.AuthenticationFailed("Usuário/e-mail ou senha inválidos.")

        refresh = RefreshToken.for_user(usuario)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "usuario": {"id": usuario.id, "nome": usuario.username, "email": usuario.email},
        }


class FilmeSerializer(serializers.ModelSerializer):
    imagem_url = serializers.SerializerMethodField()
    favorito_id = serializers.SerializerMethodField()

    class Meta:
        model = Filme
        fields = [
            "id",
            "titulo",
            "sinopse",
            "genero",
            "ano_lancamento",
            "imagem",
            "imagem_url",
            "favorito_id",
        ]

    def get_imagem_url(self, filme):
        """Devolve sempre uma URL completa para o pôster do filme."""
        if not filme.imagem:
            return None
        if filme.imagem.startswith(("http://", "https://")):
            return filme.imagem
        caminho = static(filme.imagem)
        request = self.context.get("request")
        return request.build_absolute_uri(caminho) if request else caminho

    def get_favorito_id(self, filme):
        """ID do favorito do usuário logado para este filme (ou null)."""
        mapa_favoritos = self.context.get("mapa_favoritos", {})
        return mapa_favoritos.get(filme.id)


class FavoritoSerializer(serializers.ModelSerializer):
    filme = FilmeSerializer(read_only=True)
    filme_id = serializers.PrimaryKeyRelatedField(
        queryset=Filme.objects.all(), source="filme", write_only=True
    )

    class Meta:
        model = Favorito
        fields = ["id", "filme", "filme_id", "data_favoritado"]
        read_only_fields = ["id", "data_favoritado"]
