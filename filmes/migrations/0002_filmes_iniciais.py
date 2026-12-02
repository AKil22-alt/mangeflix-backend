"""
Migração de dados: cadastra os filmes iniciais do catálogo (mínimo de 10).
Novos filmes podem ser cadastrados pelo Django Admin.
"""

from django.db import migrations

FILMES_INICIAIS = [
    ('Matrix', 'Um hacker descobre que a realidade em que vive é uma simulação criada por máquinas e se junta a um grupo de rebeldes para libertar a humanidade.', 'Ficção científica', 1999, 'posters/matrix.svg'),
    ('Interestelar', 'Com a Terra cada vez mais inabitável, um grupo de astronautas atravessa um buraco de minhoca em busca de um novo lar para a humanidade.', 'Ficção científica', 2014, 'posters/interestelar.svg'),
    ('A Origem', 'Um ladrão especializado em invadir sonhos recebe a missão inversa: implantar uma ideia na mente de um herdeiro bilionário.', 'Ação', 2010, 'posters/a-origem.svg'),
    ('O Rei Leão', 'O jovem leão Simba foge após a morte do pai e precisa encontrar coragem para retornar e assumir seu lugar como rei.', 'Animação', 1994, 'posters/o-rei-leao.svg'),
    ('Toy Story', 'Os brinquedos de Andy ganham vida quando ninguém está olhando, e o caubói Woody sente seu posto ameaçado pelo astronauta Buzz Lightyear.', 'Animação', 1995, 'posters/toy-story.svg'),
    ('A Viagem de Chihiro', 'Durante uma mudança, a pequena Chihiro entra em um mundo mágico de espíritos e precisa trabalhar em uma casa de banhos para salvar os pais.', 'Animação', 2001, 'posters/a-viagem-de-chihiro.svg'),
    ('O Poderoso Chefão', 'A saga da família Corleone, em que o filho mais novo é arrastado para os negócios da máfia comandados pelo pai.', 'Drama', 1972, 'posters/o-poderoso-chefao.svg'),
    ('Viva - A Vida é uma Festa', 'Miguel sonha em ser músico e, no Dia dos Mortos, acaba na Terra dos Mortos, onde descobre a verdadeira história da sua família.', 'Animação', 2017, 'posters/viva.svg'),
    ('Parasita', 'Uma família pobre se infiltra, um a um, na rotina de uma família rica, até que um segredo escondido na casa muda tudo.', 'Suspense', 2019, 'posters/parasita.svg'),
    ('De Volta para o Futuro', 'O adolescente Marty McFly viaja acidentalmente para 1955 em um DeLorean e precisa garantir que seus pais se apaixonem.', 'Aventura', 1985, 'posters/de-volta-para-o-futuro.svg'),
    ('Jurassic Park', 'Um parque temático com dinossauros clonados sai do controle durante a visita de um grupo de especialistas.', 'Aventura', 1993, 'posters/jurassic-park.svg'),
    ('Cidade de Deus', 'Buscapé cresce em uma comunidade do Rio de Janeiro e registra com sua câmera a escalada da violência entre os anos 60 e 80.', 'Drama', 2002, 'posters/cidade-de-deus.svg'),
]


def cadastrar_filmes(apps, schema_editor):
    Filme = apps.get_model("filmes", "Filme")
    for titulo, sinopse, genero, ano, imagem in FILMES_INICIAIS:
        Filme.objects.get_or_create(
            titulo=titulo,
            defaults={
                "sinopse": sinopse,
                "genero": genero,
                "ano_lancamento": ano,
                "imagem": imagem,
            },
        )


def remover_filmes(apps, schema_editor):
    Filme = apps.get_model("filmes", "Filme")
    Filme.objects.filter(titulo__in=[f[0] for f in FILMES_INICIAIS]).delete()


class Migration(migrations.Migration):
    dependencies = [("filmes", "0001_inicial")]

    operations = [migrations.RunPython(cadastrar_filmes, remover_filmes)]
