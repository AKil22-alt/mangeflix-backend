from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from .models import Favorito, Filme

Usuario = get_user_model()
SENHA = "SenhaForte@2026"


class BaseTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.usuario = Usuario.objects.create_user("ana", "ana@email.com", SENHA)
        self.outro_usuario = Usuario.objects.create_user("bruno", "bruno@email.com", SENHA)
        self.filme = Filme.objects.create(
            titulo="Filme Teste",
            sinopse="Sinopse de teste",
            genero="Drama",
            ano_lancamento=2020,
            imagem="https://exemplo.com/poster.jpg",
        )

    def autenticar(self, usuario="ana"):
        resposta = self.client.post(
            "/api/login/", {"usuario": usuario, "senha": SENHA}, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resposta.data['access']}")


class CadastroTests(BaseTestCase):
    def test_cadastro_com_sucesso(self):
        resposta = self.client.post(
            "/api/cadastro/",
            {
                "nome": "carla",
                "email": "carla@email.com",
                "senha": SENHA,
                "confirmacao_senha": SENHA,
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Usuario.objects.filter(username="carla").exists())
        self.assertNotIn("senha", resposta.data)

    def test_cadastro_senhas_diferentes(self):
        resposta = self.client.post(
            "/api/cadastro/",
            {
                "nome": "carla",
                "email": "carla@email.com",
                "senha": SENHA,
                "confirmacao_senha": "outraSenha@1",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("confirmacao_senha", resposta.data)

    def test_cadastro_email_duplicado(self):
        resposta = self.client.post(
            "/api/cadastro/",
            {
                "nome": "outra",
                "email": "ANA@email.com",
                "senha": SENHA,
                "confirmacao_senha": SENHA,
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", resposta.data)

    def test_cadastro_campos_obrigatorios(self):
        resposta = self.client.post("/api/cadastro/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ("nome", "email", "senha", "confirmacao_senha"):
            self.assertIn(campo, resposta.data)


class LoginTests(BaseTestCase):
    def test_login_com_usuario(self):
        resposta = self.client.post(
            "/api/login/", {"usuario": "ana", "senha": SENHA}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertIn("access", resposta.data)
        self.assertEqual(resposta.data["usuario"]["nome"], "ana")

    def test_login_com_email(self):
        resposta = self.client.post(
            "/api/login/", {"usuario": "ana@email.com", "senha": SENHA}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_login_credenciais_invalidas(self):
        resposta = self.client.post(
            "/api/login/", {"usuario": "ana", "senha": "errada"}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)


class FilmeTests(BaseTestCase):
    def test_catalogo_inicial_tem_ao_menos_10_filmes(self):
        # Os filmes iniciais são criados pela migração 0002
        self.assertGreaterEqual(Filme.objects.count(), 10)

    def test_listar_filmes(self):
        resposta = self.client.get("/api/filmes/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(resposta.data), 10)

    def test_consultar_filme(self):
        resposta = self.client.get(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["titulo"], "Filme Teste")
        self.assertIsNone(resposta.data["favorito_id"])

    def test_filtrar_por_busca(self):
        resposta = self.client.get("/api/filmes/?busca=teste")
        self.assertEqual([f["titulo"] for f in resposta.data], ["Filme Teste"])

    def test_filme_mostra_se_esta_favoritado(self):
        favorito = Favorito.objects.create(usuario=self.usuario, filme=self.filme)
        self.autenticar()
        resposta = self.client.get(f"/api/filmes/{self.filme.id}/")
        self.assertEqual(resposta.data["favorito_id"], favorito.id)


class FavoritoTests(BaseTestCase):
    def test_favoritos_exigem_autenticacao(self):
        self.assertEqual(
            self.client.get("/api/favoritos/").status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        resposta = self.client.post(
            "/api/favoritos/", {"filme_id": self.filme.id}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_adicionar_favorito(self):
        self.autenticar()
        resposta = self.client.post(
            "/api/favoritos/", {"filme_id": self.filme.id}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resposta.data["filme"]["id"], self.filme.id)
        self.assertTrue(
            Favorito.objects.filter(usuario=self.usuario, filme=self.filme).exists()
        )

    def test_usuario_vem_do_token_e_nao_do_corpo(self):
        self.autenticar()
        self.client.post(
            "/api/favoritos/",
            {"filme_id": self.filme.id, "usuario": self.outro_usuario.id},
            format="json",
        )
        favorito = Favorito.objects.get(filme=self.filme)
        self.assertEqual(favorito.usuario, self.usuario)

    def test_nao_permite_favoritar_duas_vezes(self):
        self.autenticar()
        self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        resposta = self.client.post(
            "/api/favoritos/", {"filme_id": self.filme.id}, format="json"
        )
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Favorito.objects.filter(usuario=self.usuario).count(), 1)

    def test_usuario_ve_apenas_os_proprios_favoritos(self):
        Favorito.objects.create(usuario=self.outro_usuario, filme=self.filme)
        self.autenticar()
        resposta = self.client.get("/api/favoritos/")
        self.assertEqual(resposta.data, [])

    def test_remover_favorito(self):
        favorito = Favorito.objects.create(usuario=self.usuario, filme=self.filme)
        self.autenticar()
        resposta = self.client.delete(f"/api/favoritos/{favorito.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Favorito.objects.filter(id=favorito.id).exists())

    def test_nao_remove_favorito_de_outro_usuario(self):
        favorito = Favorito.objects.create(usuario=self.outro_usuario, filme=self.filme)
        self.autenticar()
        resposta = self.client.delete(f"/api/favoritos/{favorito.id}/")
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Favorito.objects.filter(id=favorito.id).exists())

    def test_favoritos_permanecem_apos_novo_login(self):
        self.autenticar()
        self.client.post("/api/favoritos/", {"filme_id": self.filme.id}, format="json")
        self.client.credentials()  # "logout"
        self.autenticar()
        resposta = self.client.get("/api/favoritos/")
        self.assertEqual(len(resposta.data), 1)
