# Pão & Prosa

Site de uma padaria fictícia, feito como trabalho da disciplina de Construção de Backend (Análise e Desenvolvimento de Sistemas, IESB).

O problema do trabalho é que os clientes enfrentam filas longas e precisam ir até a padaria para comprar. No site o cliente vê os produtos, coloca no carrinho e faz o pedido pela internet, para retirar na padaria ou receber em casa.

## O que o site tem

- Página inicial
- Catálogo com os produtos que estão no banco de dados
- Carrinho de compras
- Pedido com retirada ou entrega
- Painel de administração do Django para cadastrar produtos e ver os pedidos

## Tecnologias

- Python
- Django 5.2
- SQLite
- HTML, CSS e Bootstrap 5.3

## Como executar (Windows / PowerShell)

Crie o ambiente virtual:

```powershell
python -m venv venv
```

Instale as dependências:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Crie o arquivo `.env` com uma chave secreta. Ele não vai para o GitHub, então cada computador precisa do seu:

```powershell
.\venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key as g; open('.env','x',encoding='utf-8').write('SECRET_KEY=' + g() + '\n')"
```

Crie o banco de dados:

```powershell
.\venv\Scripts\python.exe manage.py migrate
```

Crie um usuário para entrar no painel de administração:

```powershell
.\venv\Scripts\python.exe manage.py createsuperuser
```

Inicie o servidor:

```powershell
.\venv\Scripts\python.exe manage.py runserver
```

Depois acesse http://127.0.0.1:8000/ no navegador. O painel de administração fica em http://127.0.0.1:8000/admin/, onde dá para cadastrar os produtos.

Para rodar os testes:

```powershell
.\venv\Scripts\python.exe manage.py test
```
