# Triagem de segurança — dezembro de 2026

Primeira execução do workflow `Security` (ADR 0012) e o que foi feito com
cada achado.

- **Antes:** run [47829752848](https://github.com/Adriano2712/noAr/actions/runs/47829752848)
  (commit `796a769`): 6 de 7 jobs falhando.
- **Depois:** run [47834839398](https://github.com/Adriano2712/noAr/actions/runs/47834839398)
  (commit `5f3bb9c`): 7 de 7 passando, com uma única supressão (T1/T2,
  falso positivo, justificada em `.gitleaks.toml`).

Classificação: **real** (corrigido), **falso positivo** (o scanner errou) ou
**risco aceito** (é real, mas fica de fora do gate de propósito, com motivo).

## Achados dos scanners

| # | Ferramenta | Regra / ID | Onde | Sev. | Classificação | Justificativa | Commit |
|---|---|---|---|---|---|---|---|
| T1 | Gitleaks | generic-api-key | `backend/tests/conftest.py:8` | — | Falso positivo | Chave JWT fixa usada só pelo pytest; nunca existiu em provedor nenhum. Produção usa a chave gerada pelo Render. | `752d232` (allowlist restrita à regra, aos arquivos e ao valor) |
| T2 | Gitleaks | generic-api-key | `backend/tests/alerts/conftest.py:12` | — | Falso positivo | Mesma chave de teste. | `752d232` |
| T3 | Semgrep + Trivy | `dockerfile.security.missing-user` / DS-0002 | `backend/Dockerfile` | HIGH | Real | A imagem que roda no Render executava a API como root. Agora roda com uid 10001, com código e venv só leitura. | `07ae873`, verificado no CI por `d655a2d` |
| T4 | Semgrep + Trivy | `dockerfile.security.missing-user` / DS-0002 | `web/Dockerfile` | HIGH | Real (só dev) | Imagem do ambiente local. Agora roda como o usuário `node`. | `f8b4bda` |
| T5 | Trivy | DS-0026 (sem HEALTHCHECK) | os dois Dockerfiles | LOW | Risco aceito | Abaixo do gate. O Render checa `/health` pelo `render.yaml`; o compose é ambiente local. | — |
| T6 | pip-audit + Trivy | PYSEC-2026-4320 / CVE-2026-144304 (certifi 2026.7.22) | `backend/uv.lock` | CRITICAL | Real | O httpx valida o TLS dos sites monitorados com esse bundle; uma CA com chaves comprometidas permitiria forjar respostas. | `0556a70` |
| T7 | pip-audit + Trivy | CVE-2026-128089 (dnspython 2.9.0) | `backend/uv.lock` | HIGH | Real, não alcançável | Vem via email-validator; a falha é no parser de zone file, que o noAr não chama. Atualizado mesmo assim. | `e09260c` |
| T8 | pip-audit | CVE-2026-126360 (opentelemetry-api 1.45.1) | `backend/uv.lock` | — | Real, não alcançável | Vem via fastapi; ReDoS na extração de `traceparent`, que o noAr não usa. Atualizado mesmo assim. | `ca346aa` |
| T9 | Trivy | CVE-2026-107494, CVE-2026-124709 (openssl), CVE-2026-124851 (libzstd1) | imagem `api` (Debian 13.8) | HIGH | Real | Fixar a imagem base mais nova não bastou: ela ainda vinha com o openssl vulnerável. O build agora aplica as atualizações de segurança do Debian. | `ecbf8fb`, `5f3bb9c` |
| T10 | Trivy (efeito colateral) | — | imagem `api`: `/root/.cache/uv` | — | Real (higiene) | O cache do uv ia para a imagem, com uma segunda cópia de cada pacote. | `b972bc4` |
| T11 | Trivy + npm audit | CVE-2026-137197/137198/137199 (cross-spawn 7.0.6) | `web/package-lock.json` | CRITICAL | Real (só dev) | Dependência transitiva do eslint; atualizada dentro da faixa permitida. | `ef50f55` |
| T12 | Trivy | 20 CVEs (tar 7.5.22) | imagem `web`: npm embutido no `node:24-alpine` | HIGH | Real (só dev) | A correção exige `tar` 8, que nem o npm mais recente adotou. Como o container só roda `next dev`, o npm saiu da imagem final. | `7e962e8`, `870b98a` |
| T13 | npm audit (fora do gate) | 7 moderate (cadeia typescript-eslint, minimatch) | `web/package-lock.json` | MODERATE | Risco aceito | Só ferramentas de lint em dev, abaixo de high. O Dependabot acompanha. | — |

## Revisão manual (não veio de scanner)

| # | Item | Situação | Classificação | Commit |
|---|---|---|---|---|
| M1 | JWT | HS256 com lista fixa de algoritmos no decode, expiração de 24h | OK | — |
| M2 | Força da `API_SECRET_KEY` | Nada impedia uma chave curta em produção. Agora a API não sobe com menos de 32 caracteres. | Real (baixo) | `61b6420` |
| M3 | CORS | Lista explícita de origens, sem credenciais | OK | — |
| M4 | Headers no frontend | Só havia o HSTS da Vercel. Agora: `frame-ancestors 'none'`, `X-Frame-Options`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`. | Real (baixo) | `f7c9db4` |
| M5 | Headers na API | Faltava `nosniff`. Agora: `nosniff`, `X-Frame-Options`, `Referrer-Policy`. | Real (baixo) | `7894a9c` |

## Correções no próprio pipeline

| Problema | Commit |
|---|---|
| Sem `shell: bash` explícito, o GitHub roda os passos sem `pipefail`, e `pip-audit \| tee` passava verde com 4 vulnerabilidades no próprio relatório. | `895d712`, `796a769` |
