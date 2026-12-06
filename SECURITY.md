# Política de segurança

## Versões suportadas

O noAr é um projeto pessoal publicado a partir da branch `main`. Só a versão
mais recente da `main` (a que está em produção) recebe correções; não há
releases versionadas.

| Versão | Suportada |
|---|---|
| `main` (última) | ✅ |
| commits anteriores | ❌ |

## Como reportar uma vulnerabilidade

**Não abra issue pública.** Use o reporte privado do GitHub:

1. Vá em [**Security → Report a vulnerability**](https://github.com/Adriano2712/noAr/security/advisories/new).
2. Descreva o problema, como reproduzir e o impacto que você enxerga.

O relatório fica visível só para o mantenedor até a correção.

Ajuda muito incluir: a URL ou o endpoint afetado, os passos para reproduzir,
e se exige estar logado. Por favor, não teste contra contas de outras
pessoas e não rode carga contra a instância pública: ela está num plano
gratuito e cai fácil.

## Prazos

Projeto mantido por uma pessoa, no tempo livre. Prazos realistas:

- **Confirmação de recebimento:** até 7 dias.
- **Avaliação inicial** (se é real e qual a gravidade): até 14 dias.
- **Correção:** depende da gravidade. Falhas críticas têm prioridade sobre
  qualquer outra coisa no projeto.

Depois da correção, o advisory é publicado com crédito a quem reportou, se
a pessoa quiser.

## O que é verificado automaticamente

A cada push na `main`, a cada pull request e toda segunda-feira, o workflow
[`Security`](.github/workflows/security.yml) roda:

- **Semgrep:** análise estática do código Python e TypeScript (regras OWASP
  Top Ten).
- **Gitleaks:** segredos no repositório e em todo o histórico.
- **pip-audit e npm audit:** dependências de produção com vulnerabilidade
  conhecida.
- **Trivy:** configuração dos Dockerfiles e as imagens construídas.
- **Dependabot:** atualizações semanais de dependências, imagens e actions.

Os motivos e limites de cada escolha estão no
[ADR 0012](docs/adr/0012-seguranca-no-ci.md), e a triagem da primeira
execução em [`docs/security/triagem-2026-12.md`](docs/security/triagem-2026-12.md).

Isso é uma camada de automação, não uma auditoria: scanners acham padrões
conhecidos e versões vulneráveis, não falhas de lógica. Reportes manuais são
bem-vindos justamente por isso.
