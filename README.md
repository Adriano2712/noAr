# NoAr

[![CI](https://github.com/Adriano2712/noAr/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Adriano2712/noAr/actions/workflows/ci.yml)
[![Security](https://github.com/Adriano2712/noAr/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/Adriano2712/noAr/actions/workflows/security.yml)

NoAr verifica sites e APIs em intervalos regulares, guarda o histórico, abre
incidentes quando algo cai, avisa por e-mail, Telegram e webhook, e publica
uma página de status. É multiusuário: cada conta enxerga apenas os seus
dados.

Projeto de portfólio: foco em agendamento confiável, concorrência, modelagem
de dados de série temporal, segurança aplicada (SSRF e isolamento entre
contas) e operação. Veja as decisões de arquitetura em [`docs/adr/`](docs/adr).

> **Status:** Fase 8 — atualizações em tempo real. Dashboard, detalhe do
> monitor e página de status pública se atualizam sozinhos quando um
> monitor muda de estado, via Server-Sent Events alimentados por
> `LISTEN`/`NOTIFY` do Postgres, sem fila externa (ver
> [ADR 0010](docs/adr/0010-tempo-real-via-postgres-listen-notify.md)).

## Telas

**Dashboard:** monitores da conta com o estado atual de cada um, atualizado
em tempo real.

<p>
  <img src="docs/screenshots/dashboard.png" alt="Dashboard com quatro monitores, três no ar e um fora do ar" width="49%">
  <img src="docs/screenshots/dashboard-dark.png" alt="Dashboard no tema escuro" width="49%">
</p>

**Detalhe do monitor:** uptime das últimas checagens, gráfico de tempo de
resposta e histórico de incidentes. À direita, um monitor fora do ar com
incidente em aberto.

<p>
  <img src="docs/screenshots/monitor-detalhe.png" alt="Detalhe de um monitor no ar, com 100% de uptime e gráfico de tempo de resposta" width="49%">
  <img src="docs/screenshots/monitor-incidente.png" alt="Detalhe de um monitor fora do ar, com 0% de uptime e um incidente em aberto" width="49%">
</p>

**Página de status pública** (sem login) e **configuração de notificações**
(Telegram e webhook, além do e-mail):

<p>
  <img src="docs/screenshots/pagina-de-status.png" alt="Página de status pública avisando que alguns serviços estão fora do ar" width="49%">
  <img src="docs/screenshots/configuracoes.png" alt="Tela de configuração de notificações" width="49%">
</p>

**Login:**

<img src="docs/screenshots/login.png" alt="Tela de login" width="49%">

## Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 assíncrono
  (asyncpg), Alembic, httpx assíncrono. Gerenciado com [uv](https://docs.astral.sh/uv/).
- **Worker:** processo separado, mesma base de código do backend.
- **Banco:** PostgreSQL 16. Sem Redis — agendamento via Postgres
  (`SELECT ... FOR UPDATE SKIP LOCKED`, ver [ADR 0003](docs/adr/0003-agendamento-via-postgres-sem-fila-externa.md)).
- **Frontend:** Next.js (App Router) + TypeScript + Tailwind, gráficos com
  Recharts. Cliente de API tipado a partir do OpenAPI da API
  ([openapi-typescript](https://openapi-ts.dev/) + [openapi-fetch](https://openapi-ts.dev/openapi-fetch/)).
- **Tempo real:** Server-Sent Events (SSE).
- **Qualidade:** ruff, mypy, pytest, Vitest, Playwright, pre-commit.
- **CI:** GitHub Actions, espelhando os comandos locais (`task ci`).

Detalhes e justificativas completas em [ADR 0002](docs/adr/0002-stack-tecnologica-fixa.md).

## Pré-requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) com WSL2
- [go-task](https://taskfile.dev/installation/)
- Python 3.12+ e [uv](https://docs.astral.sh/uv/) (só para rodar lint/testes
  fora do Docker)
- Node.js 22+ (só para rodar lint/testes do frontend fora do Docker)

## Rodando o projeto

Copie o arquivo de ambiente de exemplo (todos os valores são fictícios):

```bash
cp .env.example .env
```

Suba a stack completa:

```bash
task up
# equivalente: docker compose up -d
```

Serviços disponíveis depois do `up`:

| Serviço | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API | http://localhost:8000 |
| Mailpit (e-mails de teste) | http://localhost:8025 |
| Demo target (site falso monitorado) | http://localhost:8081 |
| Webhook receiver (demonstração) | http://localhost:8082 |

Para parar:

```bash
task down
# equivalente: docker compose down
```

## Comandos de desenvolvimento

Todo comando do Taskfile tem um equivalente sem go-task, mostrado entre
parênteses.

| Comando | O que faz |
|---|---|
| `task up` | Sobe a stack completa (`docker compose up -d`) |
| `task down` | Derruba a stack (`docker compose down`) |
| `task logs` | Acompanha os logs de todos os serviços (`docker compose logs -f`) |
| `task backend:install` | Instala dependências do backend (`cd backend && uv sync`) |
| `task backend:lint` | Lint do backend (`cd backend && uv run ruff check .`) |
| `task backend:format` | Formata o backend (`cd backend && uv run ruff format .`) |
| `task backend:typecheck` | Checagem de tipos do backend (`cd backend && uv run mypy src`) |
| `task backend:test` | Testes do backend (`cd backend && uv run pytest`); requer Postgres acessível em `localhost:5432` (`task up`, ou pelo menos `docker compose up -d db`) |
| `task db:upgrade` | Aplica as migrações pendentes no Postgres local |
| `task db:revision -- "mensagem"` | Gera uma nova migração a partir de mudanças nos modelos |
| `task db:seed` | Cria um usuário + monitor de demonstração apontando pro `demo-target` (requer `task up`) |
| `task web:install` | Instala dependências do frontend (`cd web && npm install`) |
| `task web:lint` | Lint do frontend (`cd web && npm run lint`) |
| `task web:typecheck` | Checagem de tipos do frontend (`cd web && npm run typecheck`) |
| `task web:test` | Testes unitários do frontend (`cd web && npm run test`) |
| `task web:e2e` | Testes end-to-end, contra um build de produção próprio (porta 3100, sem o servidor de dev do `docker compose`); requer `api`/`db` rodando |
| `task web:generate-types` | Regenera `web/lib/api/schema.d.ts` a partir do OpenAPI da API; requer `task up` |
| `task ci` | Roda tudo que a CI roda: lint + tipos + testes, backend e frontend |

## Adicionando uma dependência

Os containers de dev rodam sem root e não instalam nada sozinhos (ver
[ADR 0012](docs/adr/0012-seguranca-no-ci.md)): o venv do backend é só
leitura e a imagem do frontend não traz npm. Depois de instalar no host
(`uv add` em `backend/`, `npm install` em `web/`), reconstrua o serviço:

```bash
docker compose up -d --build api worker   # backend
docker compose up -d --build --renew-anon-volumes web   # frontend
```

O `--renew-anon-volumes` recria o volume anônimo de `node_modules`, que
senão continuaria com o conteúdo da imagem anterior.

## Estrutura do repositório

```
backend/    api (FastAPI) e worker, mesma base de código Python
web/        frontend Next.js
demo-target/   página estática servida pelo serviço demo-target
docs/adr/   decisões de arquitetura (ADRs)
docs/security/   triagens do workflow de segurança
```

## Autenticação

`POST /auth/register` (e-mail + senha) e `POST /auth/login` (devolve um
token JWT). Use `Authorization: Bearer <token>` nas chamadas a `/monitors` e
`/auth/me`. Detalhes e trade-offs em [ADR 0006](docs/adr/0006-autenticacao-via-jwt-bearer.md).

## Alertas

Abertura/fechamento de incidente avisa por e-mail (sempre, via Mailpit em
dev) e, se a conta tiver `telegram_chat_id`/`webhook_url` configurados em
"Notificações" no dashboard (ou via `PATCH /auth/me`), também por Telegram e
webhook. Um canal fora do ar nunca impede os outros nem o processamento da
checagem. Detalhes em [ADR 0008](docs/adr/0008-alertas-best-effort.md).

## Página de status

Qualquer monitor pode ser marcado como público na sua página de detalhe.
Monitores públicos de uma conta aparecem, sem login, em
`/status/{id-da-conta}` (o link "Página de status" no dashboard já aponta
para a sua). Detalhes e trade-offs em [ADR 0009](docs/adr/0009-pagina-de-status-publica.md).

## Segurança

Este projeto monitora URLs informadas por usuários, o que expõe risco de
SSRF (Server-Side Request Forgery). Tanto o cadastro de monitor quanto o
worker bloqueiam esquemas diferentes de `http`/`https` e IPs
privados/loopback/link-local resolvidos na hora (ver
[ADR 0005](docs/adr/0005-protecao-basica-contra-ssrf.md)); a guarda ainda não
fecha a janela de DNS rebinding, documentado na própria ADR como
endurecimento futuro.

Além disso, o workflow [`Security`](.github/workflows/security.yml) roda a
cada push na `main`, a cada pull request e toda segunda-feira:

| Verificação | Ferramenta |
|---|---|
| Padrões inseguros no código (OWASP Top Ten) | Semgrep |
| Segredos no repositório e em todo o histórico | Gitleaks |
| Dependências de produção com CVE | pip-audit e npm audit |
| Dockerfiles e imagens construídas | Trivy |
| Atualização semanal de dependências, imagens e actions | Dependabot |

As actions são fixadas por SHA, as imagens por digest, e os containers rodam
sem root. A primeira execução achou e corrigiu dependências vulneráveis,
containers rodando como root e pacotes do sistema desatualizados; a triagem
de cada achado está em [`docs/security/triagem-2026-12.md`](docs/security/triagem-2026-12.md)
e as decisões no [ADR 0012](docs/adr/0012-seguranca-no-ci.md).

Para reportar uma vulnerabilidade, veja o [`SECURITY.md`](SECURITY.md).

## Limitações conhecidas

- **Falso "fora do ar" em sites com proteção anti-bot agressiva.** O worker
  faz a checagem com `httpx`, sem navegador nem execução de JavaScript. Um
  CDN que bloqueia por fingerprint de cliente HTTP (TLS/HTTP2), não só por
  User-Agent, pode devolver 403 (geralmente uma página de "verificação")
  para o worker mesmo com o site respondendo normalmente a qualquer
  navegador real. O monitor reporta "down" porque, do ponto de vista dele,
  a resposta não foi 2xx/3xx — não há como diferenciar isso de um site
  realmente fora do ar sem imitar um navegador de verdade. Se isso
  acontecer com um site seu, a solução é liberar o IP de onde o worker roda
  na allowlist de bot-protection do próprio CDN/hospedagem; não é algo que
  o NoAr consiga contornar de forma confiável.
- **E-mail sempre via Mailpit em dev.** Alertas por e-mail nunca saem da
  máquina em desenvolvimento — eles ficam só em http://localhost:8025. Se
  o endereço cadastrado na conta (`PATCH /auth/me`) estiver incorreto, o
  e-mail "chega" no Mailpit mesmo assim; não há validação de que o
  endereço realmente existe.

## Deploy (gratuito)

Tudo em planos gratuitos: frontend na Vercel, API e agendador num único web
service do Render, banco no Supabase. O plano gratuito do Render não tem
background workers, então o agendador roda dentro da API
(`RUN_WORKER_IN_API=true`). Motivos e trade-offs em
[ADR 0011](docs/adr/0011-deploy-gratuito.md).

1. **Banco (Supabase).** Crie um projeto na região *East US (North
   Virginia)*, a mesma do Render no `render.yaml`, com **Data API
   desligada** (o NoAr acessa o banco só pela própria API; com ela ligada,
   as tabelas, inclusive a de usuários, ficariam expostas via REST). Copie, em *Connect*, a string do
   **Session pooler** (porta 5432; não use o *transaction pooler*, que
   quebra o `LISTEN` do tempo real). Troque o começo `postgresql://` por
   `postgresql+asyncpg://` e acrescente `?ssl=require` no final.
2. **API (Render).** *New → Blueprint*, aponte para este repositório e o
   Render lê o [`render.yaml`](render.yaml). Preencha `DATABASE_URL` com a
   string do passo 1 e `CORS_ALLOWED_ORIGINS` com o domínio da Vercel (dá
   para ajustar depois do passo 3). As migrações rodam sozinhas a cada
   início do container.
3. **Frontend (Vercel).** Importe o repositório com *Root Directory* `web`
   e defina `NEXT_PUBLIC_API_BASE_URL` com a URL do Render (por exemplo,
   `https://noar-api.onrender.com`).
4. **Manter acordado.** O Render desliga o serviço após 15 minutos sem
   tráfego. Agende em um serviço como o [cron-job.org](https://cron-job.org)
   uma chamada a `https://<sua-api>.onrender.com/health` a cada 10 minutos.

Alertas por e-mail só saem com um SMTP real (`SMTP_HOST`, `SMTP_PORT`,
`SMTP_FROM`); sem ele, Telegram e webhook continuam funcionando.

## Licença

[MIT](LICENSE)
