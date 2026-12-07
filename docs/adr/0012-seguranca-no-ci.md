# 0012 - Segurança automatizada no CI

- Status: aceito
- Data: 2026-12-06

## Contexto

O noAr é público, roda em produção (ADR 0011) e recebe URLs de usuários
(ADR 0005). Até aqui, o CI (`ci.yml`) checava lint, tipos e testes, mas nada
olhava para dependências com CVE, segredos no histórico, padrões inseguros
no código ou para as imagens de container. Uma dependência vulnerável podia
chegar à produção sem ninguém perceber, e só descobriríamos se alguém
procurasse.

Restrições: custo zero, sem conta em serviço externo e sem mexer no
`ci.yml`.

## Decisão

Um workflow separado, `.github/workflows/security.yml`, roda em todo push na
`main`, em todo pull request e toda segunda-feira (para pegar CVEs novas em
dependências que não mudaram). Cada scanner falha o job quando acha algo
acima do limite e sempre salva o relatório completo como artifact.

| Ferramenta | O que verifica | Gate (falha o job) |
|---|---|---|
| **Semgrep** (`semgrep scan`, regras `p/python`, `p/typescript`, `p/owasp-top-ten`) | Código do `backend/` e do `web/`, incluindo Dockerfiles | WARNING ou ERROR |
| **Gitleaks** (binário oficial) | Repositório inteiro, com todo o histórico | Qualquer segredo |
| **pip-audit** | Dependências de produção exportadas do `uv.lock` | Qualquer vulnerabilidade conhecida |
| **npm audit** | Dependências de produção do `web/` | `high` ou acima |
| **Trivy config** | Dockerfiles | HIGH ou CRITICAL |
| **Trivy image** | As imagens `api` e `web` construídas no CI | HIGH ou CRITICAL com correção publicada |
| **Dependabot** | uv, npm, imagens base e as próprias actions | Abre PRs semanais, agrupados |

O SARIF do Semgrep e do Trivy vai para a aba *Security* (code scanning).

Regras de cadeia de suprimentos do próprio pipeline:

- Actions de terceiros fixadas por SHA de commit, com a versão em
  comentário; o Dependabot atualiza os dois juntos.
- Imagens (Semgrep, Trivy) fixadas por versão e digest; o binário do
  Gitleaks é conferido por sha256.
- `permissions: contents: read` no topo; `security-events: write` só nos
  jobs que enviam SARIF.
- Nenhum job usa segredos, e o gatilho é `pull_request` (não
  `pull_request_target`): PR de fork roda com token só leitura e o envio de
  SARIF é pulado.
- Dependabot com `cooldown` de 7 dias: não propõe uma versão recém-publicada,
  o que dá tempo de um pacote comprometido ser retirado do registry.

Decisões de calibragem:

- **npm audit com `--omit=dev`.** Dependências de dev não vão para o bundle
  nem para o servidor. O relatório completo (com dev) fica no artifact, e o
  Dependabot acompanha tudo.
- **Trivy image com `--ignore-unfixed` no gate.** Sem isso o job ficaria
  vermelho por CVEs de pacotes do sistema que ainda não têm correção, sem
  nada a fazer além de suprimir. Elas continuam nos relatórios e na aba
  Security; quando sai a correção, passam a falhar o job.
- **Imagens base fixadas por digest + `apt-get upgrade` no build da API.** A
  imagem oficial do Python demora a ser reconstruída com as correções do
  Debian (na primeira execução, a mais nova ainda tinha o openssl
  vulnerável). O build fica dependente do dia, o que é aceito.
- **Containers sem root**, verificado no CI (`id -u` dentro da imagem).
- **Supressão só com motivo e data de revisão**, por item, nunca em massa
  (`.gitleaks.toml`, `nosemgrep`, `.trivyignore`).

A primeira execução e a triagem de cada achado estão em
[`docs/security/triagem-2026-12.md`](../security/triagem-2026-12.md).

## Alternativas consideradas

- **CodeQL.** Gratuito para repositório público e mais profundo em análise
  de fluxo de dados. Ficou de fora por ora porque é lento para rodar em todo
  PR e o Semgrep já cobre os padrões do OWASP Top Ten com regras legíveis.
  É o candidato natural para complementar, não substituir.
- **Snyk.** Bom em dependências e containers, mas exige conta e token, o que
  fere a restrição de não depender de serviço externo.
- **OWASP ZAP (DAST).** Testaria a aplicação rodando, o que nenhum dos
  scanners acima faz. Exige subir API, banco e frontend no CI e montar um
  usuário de teste; fica como próximo passo.
- **`gitleaks-action` e `trivy-action`.** Usam as mesmas ferramentas, mas
  acrescentam mais uma camada de código de terceiro (e, no caso do Gitleaks,
  uma questão de licença). O binário com checksum e a imagem com digest dão
  o mesmo resultado com menos superfície.
- **Semgrep App / `semgrep ci`.** Daria painel e regras Pro, mas exige conta.

## Consequências

- Uma dependência com CVE nova faz o workflow falhar na próxima segunda,
  mesmo sem nenhum commit; o Dependabot geralmente já terá aberto o PR.
- Os relatórios ficam como artifacts por 30 dias e, como o repositório é
  público, podem ser baixados por qualquer pessoa logada no GitHub. Isso não
  revela nada que alguém não descobrisse rodando os mesmos scanners no
  código público, mas é um motivo a mais para corrigir antes de detalhar.
- As regras do Semgrep vêm do registry a cada execução: o mesmo código pode
  ganhar achados novos sem mudar nada.
- Dependência nova no backend ou no frontend agora pede rebuild da imagem de
  dev (venv só leitura no backend, imagem do `web` sem npm).

## O que fica de fora

- **Teste de segurança manual e DAST.** Scanners acham padrões e versões
  conhecidas; não acham falha de lógica (por exemplo, um endpoint que
  esquece de filtrar por conta). O isolamento entre contas é coberto por
  testes de API, não por este pipeline.
- **`docker-compose.yml`.** O Trivy não analisa arquivos do compose. Ele é
  só ambiente local, mas imagens `:latest` (mailpit, webhook-receiver)
  ficam sem verificação.
- **CSP completa no frontend.** Só `frame-ancestors`; uma CSP com
  `script-src` exigiria nonce por requisição no Next.
- **Imagem de produção do frontend.** A Vercel faz o build; o CI verifica
  as dependências (npm audit), não o ambiente da Vercel.
