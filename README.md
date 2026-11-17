# SupleNexus

## Sobre o Projeto
O **SupleNexus** é um metabuscador de suplementos alimentares que reúne, em um só lugar, os preços de produtos de várias lojas oficiais de marcas brasileiras (Max Titanium, Growth, Dark Lab, Integralmedica, Dux, Soldiers e Black Skull). Em vez de abrir site por site, o usuário faz uma única busca e compara preços, avaliações e links diretos para a compra.

A coleta dos dados é feita por **web scraping** com **Playwright** e **BeautifulSoup**, executado automaticamente todas as noites por tarefas agendadas no **Celery Beat**. A busca do usuário é interpretada por **IA (Google Gemini)**, que converte frases em linguagem natural, como "whey isolado da max até 150 reais", em filtros estruturados (tags, marca, preço máximo e medidas) aplicados na consulta ao banco de dados.

---

## Funcionalidades
- Busca em linguagem natural interpretada por IA, com filtros por marca, preço máximo e medidas (ex: 300g, 1kg).
- Coleta automática e diária de produtos (creatina, whey protein, termogênico e pré-treino) nos sites das marcas.
- Classificação do tipo de whey (concentrado, isolado, hidrolisado, 3W, blend e hipercalórico) com selos visuais.
- Filtros adicionais nos resultados: tipo de whey, somente creatina Creapure e ordenação por preço.
- Selo de marcas aprovadas pela ANVISA.
- Cadastro, login e perfil de usuário.
- Alertas de preço: o usuário define um valor desejado e recebe um e-mail quando o produto atinge esse preço.
- Recomendações na página inicial com base no histórico de buscas do usuário.
- Página de FAQ gerenciada pelo painel administrativo do Django.

---

## Tecnologias Utilizadas
* **Front-end:** Django Templates, Bootstrap 5, Bootstrap Icons
* **Back-end:** Python, Django 5.2, Celery, django-celery-beat, django-celery-results
* **Banco de dados:** PostgreSQL, Redis (cache e broker do Celery), Firebase Firestore (sincronização dos produtos)
* **IA:** Google Gemini (`google-generativeai`, modelo `gemini-2.0-flash`)
* **Web scraping:** Playwright (Chromium headless), BeautifulSoup
* **Deploy:** Gunicorn, WhiteNoise (arquivos estáticos)

---

## Instalação e Configuração

### 1. Pré-requisitos
- [Python 3.10+](https://www.python.org/downloads/)
- [PostgreSQL](https://www.postgresql.org/download/)
- [Redis](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/)
- [Git](https://git-scm.com/)
- Uma chave de API do [Google AI Studio (Gemini)](https://aistudio.google.com/)
- Um projeto no [Firebase](https://firebase.google.com/) com o Firestore ativado e a chave de conta de serviço (arquivo `.json`) baixada
- Uma conta Gmail com [senha de app](https://support.google.com/accounts/answer/185833) para o envio dos alertas por e-mail

### 2. Clonar o repositório
```bash
git clone https://github.com/PedroLovatto99/SupleNexus.git
cd SupleNexus
```

### 3. Configurar variáveis de ambiente (.env)
Crie um arquivo `.env` na raiz do projeto (mesma pasta do `manage.py`). Ele é carregado automaticamente pelo `python-dotenv` no `settings.py`.

```env
# Chave secreta do Django
SECRET_KEY=sua_chave_secreta_aqui

# Conexão com o PostgreSQL
DATABASE_URL=postgres://usuario:senha@localhost:5432/nome_do_banco

# Redis (cache e broker do Celery). Se omitido, usa redis://localhost:6379/0
REDIS_URL=redis://localhost:6379/0

# Chave da API do Google Gemini
GEMINI_KEY=sua_chave_gemini_aqui

# Caminho do arquivo de credenciais do Firebase, relativo à raiz do projeto
FIREBASE_ADMIN=nome-do-arquivo-firebase-adminsdk.json

# Conta Gmail usada para enviar os alertas de preço
EMAIL=seu_email@gmail.com
EMAIL_PASSWORD=sua_senha_de_app_aqui
```

**IMPORTANTE:** coloque o arquivo de credenciais do Firebase na raiz do projeto e nunca o envie para o repositório. A aplicação não inicia sem a variável `FIREBASE_ADMIN` apontando para um arquivo válido, pois o Firebase é inicializado no carregamento do app `sistema`.

**IMPORTANTE:** a conexão com o banco é feita com `ssl_require=True` (configuração pensada para o Render). Se o seu PostgreSQL local não tiver SSL habilitado, a conexão será recusada; nesse caso, use um banco com SSL ou ajuste essa opção no `core/settings.py` apenas no ambiente de desenvolvimento.

### 4. Rodar o projeto
O projeto não possui Docker; a execução é manual.

**Criar e ativar o ambiente virtual:**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

**Instalar as dependências e o navegador do Playwright:**
```bash
pip install -r requirements.txt
playwright install chromium
```

**Aplicar as migrations e criar um superusuário:**
```bash
python manage.py migrate
python manage.py createsuperuser
```

**Iniciar o servidor Django:**
```bash
python manage.py runserver
```

**Iniciar o worker e o agendador do Celery** (cada um em um terminal separado, com o Redis rodando):
```bash
# Worker (no Windows, adicione --pool=solo)
celery -A core worker -l info

# Agendador das tarefas de scraping
celery -A core beat -l info
```

**IMPORTANTE:** as tarefas de scraping rodam automaticamente entre 00h26 e 00h44 (horário de Brasília), uma loja a cada 3 minutos. Antes disso, o banco não terá produtos. Para popular os dados na hora, rode uma tarefa manualmente, por exemplo:
```bash
python manage.py shell -c "from apps.sistema.tasks import rodar_processo_max; rodar_processo_max()"
```

---

## Como Acessar
```bash
http://localhost:8000
```
Antes da primeira coleta, acesse o painel administrativo em `http://localhost:8000/admin` e cadastre os sites em **Sites**, usando exatamente as seguintes `scraper_key`: `maxtitanium`, `growth`, `darklab`, `integralmedica`, `dux`, `soldiers` e `blackskull`. Sem esse cadastro, os scrapers não conseguem salvar os produtos. As perguntas da página de FAQ também são cadastradas pelo painel.

---

## Estrutura de Diretórios
```text
.
├── manage.py                          # Entrypoint do Django
├── requirements.txt                   # Dependências Python
├── Seletores dos sites.txt            # Anotações dos seletores CSS de cada loja
├── Sites - código.txt                 # Rascunhos/testes dos scrapers
├── core/                              # Configuração do projeto Django
│   ├── settings.py                    # Banco, Redis, Celery Beat (agenda), e-mail, Gemini
│   ├── celery.py                      # Instância do Celery
│   ├── urls.py                        # Rotas raiz (admin + app sistema)
│   ├── asgi.py
│   └── wsgi.py                        # Usado pelo Gunicorn no deploy
└── apps/
    ├── inteligencia_artificial/       # Integração com o Google Gemini
    │   └── services/
    │       ├── contexto.py            # Prompt com as regras de interpretação da busca
    │       └── gemini.py              # analyze_user_query: busca em texto -> JSON de filtros
    └── sistema/                       # App principal (busca, usuários, alertas)
        ├── apps.py                    # Inicialização do Firebase
        ├── models.py                  # Site, ProductResult, Faq, HistoricoBusca, Alerta
        ├── views.py                   # Busca com IA, recomendações, login, perfil, alertas
        ├── urls.py                    # Rotas das páginas
        ├── forms.py                   # Formulário de cadastro de usuário
        ├── tasks.py                   # Tarefas Celery de scraping (uma por loja)
        ├── migrations/
        ├── scrapers/
        │   ├── scrape_dados.py        # Motor de scraping (Playwright + BeautifulSoup, com paginação)
        │   ├── scrapers.py            # URL e seletores CSS de cada loja
        │   └── metabuscador.py        # Orquestração: salva no banco, sincroniza Firestore, envia alertas
        ├── static/                    # CSS e imagens (logo, selos de whey, ANVISA, Creapure)
        └── templates/                 # Páginas HTML (index, resultados, faq, login, perfil, criar conta)
```
