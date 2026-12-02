from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import CadastroUsuarioView, FavoritoViewSet, FilmeViewSet, LoginView

router = DefaultRouter()
router.register(r"filmes", FilmeViewSet, basename="filme")
router.register(r"favoritos", FavoritoViewSet, basename="favorito")

urlpatterns = [
    path("cadastro/", CadastroUsuarioView.as_view(), name="cadastro"),
    path("login/", LoginView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
