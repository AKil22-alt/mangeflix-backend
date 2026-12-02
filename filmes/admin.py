from django.contrib import admin

from .models import Favorito, Filme


@admin.register(Filme)
class FilmeAdmin(admin.ModelAdmin):
    list_display = ("id", "titulo", "genero", "ano_lancamento")
    search_fields = ("titulo", "genero")
    list_filter = ("genero",)


@admin.register(Favorito)
class FavoritoAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "filme", "data_favoritado")
    list_filter = ("usuario",)
