# Pão & Prosa

Site de uma padaria fictícia com sistema de pedidos online, desenvolvido como atividade acadêmica do curso de Análise e Desenvolvimento de Sistemas do IESB.

## Objetivo

Permitir que os clientes visualizem os produtos, adicionem itens ao carrinho e façam pedidos sem enfrentar filas e sem precisar ir até a padaria apenas para consultar o que está disponível.

O sistema será desenvolvido aos poucos. Até agora o projeto tem a página inicial, o cadastro de produtos pelo painel de administração (`/admin/`), o catálogo (`/catalogo/`), o carrinho (`/carrinho/`) e os pedidos (`/pedido/`), com retirada ou entrega e sem exigir login. O visual usa Bootstrap 5.3, carregado pela internet, com ajustes em `loja/static/loja/estilo.css`. O pagamento online ainda não foi implementado.

Para cadastrar produtos, crie antes um usuário administrador com `.\venv\Scripts\python.exe manage.py createsuperuser`.

## Tecnologias

- Python
- Django 5.2
- SQLite
- HTML e CSS
- Bootstrap 5.3

## Estrutura

- `config/`: configurações e rotas principais do projeto
- `loja/`: aplicação onde ficarão as funcionalidades da padaria
- `manage.py`: utilitário de comandos do Django
- `requirements.txt`: dependências do projeto

## Como executar (Windows / PowerShell)

Na pasta do projeto, crie o ambiente virtual:

```powershell
python -m venv venv
```

Instale as dependências:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Crie o arquivo `.env` com uma chave secreta nova. Ele fica fora do Git, então cada computador precisa do seu:

```powershell
.\venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key as g; open('.env','x',encoding='utf-8').write('SECRET_KEY=' + g() + '\n')"
```

Crie o banco de dados:

```powershell
.\venv\Scripts\python.exe manage.py migrate
```

Inicie o servidor:

```powershell
.\venv\Scripts\python.exe manage.py runserver
```

Depois acesse http://127.0.0.1:8000/ no navegador. Para encerrar o servidor, pressione `Ctrl+C`.
