# MangeFlix — Backend (Django REST Framework)

API REST da plataforma **MangeFlix**, desenvolvida para a Situação de Aprendizagem de
Aplicações Web (APW). Permite cadastro e login de usuários com JWT, consulta ao catálogo
de filmes e gerenciamento da lista de filmes favoritos de cada usuário.

> Frontend (Vue.js): https://github.com/AKil22-alt/mangeflix-frontend

## Tecnologias

- Python 3.12+ e Django 5.2
- Django REST Framework
- Simple JWT (autenticação por token)
- django-cors-headers (comunicação com o frontend Vue)
- python-dotenv (variáveis de ambiente) e dj-database-url
- SQLite em desenvolvimento (PostgreSQL opcional via `DATABASE_URL`)

## Estrutura do projeto

```
mangeflix-backend/
├── mangeflix/              # Configurações do projeto Django
│   ├── settings.py         # Lê SECRET_KEY, DEBUG, banco e CORS do .env
│   └── urls.py
├── filmes/                 # App principal
│   ├── models.py           # Filme e Favorito
│   ├── serializers.py      # Cadastro, Login, Filme e Favorito
│   ├── views.py            # Endpoints da API
│   ├── urls.py             # Rotas /api/...
│   ├── services.py         # Regras de negócio dos favoritos
│   ├── filters.py          # Filtros de busca do catálogo
│   ├── admin.py            # Cadastro de filmes pelo Django Admin
│   ├── tests.py            # Testes unitários
│   ├── migrations/         # 0002 cadastra os 12 filmes iniciais
│   └── static/posters/     # Pôsteres dos filmes iniciais
├── .env.example
├── requirements.txt
└── .github/workflows/ci.yml  # Pipeline de CI (testes a cada push)
```

## Modelo de dados

| Entidade | Atributos |
|---|---|
| Usuário | modelo `User` nativo do Django (id, username, email, senha criptografada) |
| Filme | id, titulo, sinopse, genero, ano_lancamento, imagem |
| Favorito | id, usuario, filme, data_favoritado — com restrição única (usuario, filme) |

## Como executar

### 1. Clonar e criar o ambiente virtual

```bash
git clone https://github.com/AKil22-alt/mangeflix-backend.git
cd mangeflix-backend

python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configurar as variáveis de ambiente

```bash
# Windows
copy .env.example .env
# Linux / macOS
cp .env.example .env
```

Edite o `.env` e troque o `SECRET_KEY`. Para gerar uma chave:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 3. Criar o banco e rodar

```bash
python manage.py migrate          # cria as tabelas e cadastra 12 filmes
python manage.py createsuperuser  # (opcional) acesso ao /admin
python manage.py runserver
```

A API fica em `http://127.0.0.1:8000/api/` e o admin em `http://127.0.0.1:8000/admin/`.

> Em desenvolvimento mantenha `DEBUG=True` no `.env` para o Django servir as imagens dos pôsteres.

## Endpoints

| Método | Endpoint | Autenticação | Descrição |
|---|---|---|---|
| POST | `/api/cadastro/` | não | Cadastra usuário |
| POST | `/api/login/` | não | Login com usuário **ou** e-mail, retorna JWT |
| POST | `/api/token/refresh/` | não | Gera novo access token |
| GET | `/api/filmes/` | não | Lista filmes (`?busca=` e `?genero=`) |
| GET | `/api/filmes/{id}/` | não | Consulta um filme |
| GET | `/api/filmes/generos/` | não | Lista os gêneros |
| GET | `/api/favoritos/` | **sim** | Favoritos do usuário logado |
| POST | `/api/favoritos/` | **sim** | Adiciona favorito `{"filme_id": 1}` |
| DELETE | `/api/favoritos/{id}/` | **sim** | Remove um favorito |

Rotas protegidas exigem o cabeçalho `Authorization: Bearer SEU_ACCESS_TOKEN`.
O usuário do favorito é sempre obtido pelo token, nunca por um ID enviado pelo frontend.
Quando o usuário está logado, cada filme retorna `favorito_id` (ou `null`) para o frontend
saber se ele já está nos favoritos.

### Exemplos

```http
POST /api/cadastro/
{"nome": "aluno1", "email": "aluno1@email.com", "senha": "SenhaForte@2026", "confirmacao_senha": "SenhaForte@2026"}

POST /api/login/
{"usuario": "aluno1@email.com", "senha": "SenhaForte@2026"}
→ {"access": "...", "refresh": "...", "usuario": {"id": 1, "nome": "aluno1", "email": "aluno1@email.com"}}

POST /api/favoritos/      (com Authorization: Bearer ...)
{"filme_id": 3}
```

## Regras de negócio

- Um usuário não pode favoritar o mesmo filme duas vezes (validação na API + `UniqueConstraint` no banco).
- Cada usuário vê e remove apenas os próprios favoritos.
- Os favoritos ficam no banco de dados e continuam salvos após o logout.
- Novos filmes podem ser cadastrados pelo Django Admin.

## Testes

```bash
python manage.py test
```

São 20 testes unitários cobrindo cadastro, login, catálogo, autenticação e as regras dos favoritos.

## CI e branches

- O GitHub Actions (`.github/workflows/ci.yml`) roda `check`, verificação de migrações e os testes a cada push/PR em `master` e `dev`.
- `master`: versão de produção (estável).
- `dev`: desenvolvimento. Novas funcionalidades entram em `dev` e depois são mescladas em `master`.
