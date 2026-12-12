# Controle de EPIs

Sistema web desenvolvido em **Django** para controlar a entrega de Equipamentos de Proteção Individual (EPIs), com gestão de estoque, funcionários e confirmação por biometria.

## Funcionalidades

- **Funcionários** — cadastro e manutenção dos colaboradores.
- **Estoque** — controle de itens de EPI e movimentações de entrada e saída.
- **Entregas** — registro das entregas de EPIs aos funcionários.
- **Biometria** — confirmação de entrega com identificação biométrica.
- **Terminal** — interface de terminal para operação rápida das entregas.
- **Usuários** — autenticação e gestão de acesso.
- **Relatórios e documentos** — suporte a geração de PDFs (ReportLab), planilhas (openpyxl) e QR Codes.

## Tecnologias

- Python
- Django 6.0
- PostgreSQL 17
- Docker e Docker Compose
- Gunicorn e WhiteNoise
- HTML, CSS e JavaScript

## Estrutura do projeto

```
controle-epi/
├── biometria/      # confirmação biométrica de entregas
├── config/         # configurações do projeto Django
├── core/           # telas e regras centrais
├── entregas/       # registro de entregas de EPIs
├── estoque/        # itens e movimentações de estoque
├── funcionarios/   # cadastro de colaboradores
├── static/         # arquivos estáticos
├── templates/      # templates HTML
├── terminal/       # interface de terminal de operação
└── usuarios/       # autenticação e usuários
```

## Como executar com Docker

Crie um arquivo `.env` na raiz do projeto com as variáveis do banco de dados (por exemplo, `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD`) e as configurações da aplicação. Depois:

```bash
git clone https://github.com/cleylima/controle-epi.git
cd controle-epi
docker compose up --build
```

A aplicação sobe com PostgreSQL, aplica as migrações automaticamente e fica disponível em `http://localhost:8000/`.

## Como executar localmente

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Autor

**Cleyson Lima** — Desenvolvedor FullStack | Gestão de TI
[GitHub](https://github.com/cleylima) · [LinkedIn](https://www.linkedin.com/in/cleyson-l-6a0383105) · [Instagram](https://www.instagram.com/cley_lma)
