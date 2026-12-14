---
name: php-upgrade-assessment
description: >-
  Executes a complete technical and managerial assessment for PHP version upgrades
  and CVE remediation on legacy or containerized PHP repositories. Use when the
  user asks to estimate effort to upgrade PHP, respond to PHP security advisories
  or CVEs, audit PHP 8.x compatibility, or produce formal technical-executive and
  leadership reports in Markdown and monochrome B&W PDF formats.
---

# PHP Upgrade & CVE Remediation Assessment

Procedimento padronizado para levantamento técnico, análise de vulnerabilidades (CVEs), estimativa de esforço de atualização de PHP e geração de documentação formal em dois níveis (**Análise Técnica e Executiva** e **Relatório Gerencial para a Liderança**), em formatos `.md` e `.pdf` monocromático (preto e branco).

## Premissas e Estilo Obrigatório

1. **Tom institucional formal:** Utilizar redação padrão, técnica, objetiva e impessoal, adequada a relatórios corporativos e órgãos públicos. Evitar linguagem coloquial, expressões informais ou títulos conversacionais (ex.: evitar *"Situação em 30 Segundos"*, *"Por que é Urgente"*, *"Boas Notícias"*).
2. **Integridade do repositório analisado:** Nunca gravar relatórios, scripts temporários ou PDFs dentro do diretório Git do projeto analisado. Salvar toda a documentação gerada em um diretório separado fora do repositório (ex.: `documentacao-atualizacao-php/`).
3. **Sigilo de credenciais:** Caso sejam encontradas senhas ou chaves hardcoded no código-fonte, registrar o achado como observação de segurança **sem transcrever os valores sensíveis** nos relatórios.

---

## Procedimento Passo a Passo

### Etapa 1 — Validação de CVEs e Ciclo de Vida (EOL) do PHP
1. Pesquisar na web as CVEs / GHSAs informadas no contexto e confirmar no `php.net`:
   - Vetor técnico e severidade por SAPI (ex.: impacto elevado em Apache `mod_php` vs. `php-fpm`).
   - Versões mínimas corrigidas em cada branch ativo do PHP.
   - Mitigações paliativas oficiais aplicáveis via `php.ini` ou camada de borda (WAF/Ingress).
2. Verificar a tabela oficial de suporte (`php.net/supported-versions`) considerando a data atual:
   - Indicar claramente se a versão atual está em EOL (sem patch oficial).
   - **Nunca recomendar uma versão-alvo com EOL iminente** (ex.: menos de 3 meses de suporte restante). Priorizar branches com pelo menos 12 a 24 meses de suporte de segurança.

### Etapa 2 — Auditoria de Infraestrutura, Empacotamento e CI/CD
Inspecionar na raiz do repositório (e subdiretórios `k8s/`, `docker/`, `.gitlab-ci.yml`, `.github/workflows/`, `docker-compose*.yml`, `stack.yml`):
1. `Dockerfile`: imagem base (`mod_php` vs. `php-fpm`), extensões PHP instaladas e se o código-fonte é copiado para a imagem ou montado externamente.
2. Manifestos de orquestração (Kubernetes / Swarm / Compose): volumes persistentes (`PVC`/`hostPath`), limites de upload (`proxy-body-size`), variáveis de ambiente e `Secrets`.
3. Pipeline CI/CD: verificar se há etapa de build/push de imagem, branches ativas e eventuais arquivos referenciados mas ausentes no Git.
4. Configuração de banco de dados e segredos: verificar se há credenciais hardcoded ou desconexão entre `Secrets` e arquivos de configuração PHP.

### Etapa 3 — Inventário de Dependências e Varredura Estática PHP 8.x
1. Identificar o software base (framework/CMS/aplicação de prateleira ou sistema proprietário), sua versão e se há customizações locais (comparando com branches/tags ou backups no repositório).
2. Identificar bibliotecas de terceiros (`composer.json`/`composer.lock` ou bibliotecas vendoreadas manualmente) e suas versões atuais versus compatibilidade com a versão-alvo do PHP.
3. Executar o script de varredura estática sobre o diretório de código PHP:
   ```bash
   python ./scripts/scan_php8_compat.py "<caminho_do_codigo_php>"
   ```
   *(Usar `--exclude <dirs>` se necessário para separar `vendor/` ou bibliotecas vendoreadas na análise.)*
4. Registrar quantitativos objetivos: funções removidas (`each`, `create_function`, `mysql_*`, `get_magic_quotes_*`, etc.), deprecations (`utf8_encode/decode`, `strftime`, `E_STRICT`, propriedades dinâmicas, parâmetros implicitamente nulos), risco de `TypeError` (`count`/`sizeof`, funções de array), acessos diretos a superglobais, `error_reporting`, referências a `$_FILES`, referências a recursos ligados às CVEs (ex.: `upload_progress`) e extensões PHP utilizadas.

### Etapa 4 — Inspeção Somente Leitura em Produção *(quando URL for fornecida)*
Caso o usuário forneça URL de produção ou pré-produção e autorize a verificação:
1. Realizar inspeção **estritamente somente leitura** em páginas públicas (sem login, sem envio de formulários, sem testes invasivos) utilizando o subagente `browser`.
2. Validar:
   - Versão pública do software e aderência dos arquivos estáticos/interface ao repositório Git.
   - Quais módulos/endpoints estão ativos ou desabilitados em produção (ex.: APIs, XML, RSS, SPARQL, exportações) — descartando do escopo bibliotecas de módulos comprovadamente desabilitados.
   - Dimensão aproximada dos dados/última modificação (quando público) e cabeçalhos HTTP de borda (`Server`, `X-Powered-By`, `CSP`, `HSTS`, proxy/WAF).
3. Consolidar as lacunas que permanecem dependentes de validação interna pela equipe de Infraestrutura/Sustentação (ex.: diff do PVC, registry interno, versão do SGBD, logs de consumidores de API).

### Etapa 5 — Estimativa de Esforço e Cenários
Estruturar o plano de ação sempre em duas fases:
- **Fase 0 — Contenção Paliativa Imediata** (em horas): diretivas `php.ini` validadas contra o código + restrições de borda (WAF/Ingress), destacando o que pode ser mitigado imediatamente e o que exige atualização definitiva.
- **Fase 1 — Atualização Definitiva** (em horas e dias úteis para 1 desenvolvedor PHP), comparando:
  - **Cenário 1 *(geralmente recomendado)*:** Atualização *in-place* do PHP mantendo a versão atual da aplicação, atualizando dependências incompatíveis e corrigindo o núcleo.
  - **Cenário 2 *(quando aplicável a software de prateleira)*:** Atualização simultânea da aplicação base para versão mais recente + migração das customizações locais.

### Etapa 6 — Geração da Documentação Padronizada (`.md` e `.pdf` P&B)
1. Criar diretório dedicado fora do repositório Git analisado: `<pasta_workspace>/documentacao-atualizacao-php/`.
2. Gerar dois arquivos Markdown distintos seguindo rigorosamente as estruturas de referência:
   - **Documento Técnico e Executivo:** seguir [technical-template.md](./references/technical-template.md) → salvar como `analise-tecnica-executiva-php-<sistema>.md`.
   - **Relatório Gerencial (Liderança):** seguir [leadership-template.md](./references/leadership-template.md) → salvar como `resumo-lideranca-atualizacao-php-<sistema>.md`.
3. Converter ambos os arquivos Markdown para PDF formal monocromático (preto e branco, A4) executando:
   ```bash
   python ./scripts/render_formal_pdf.py --dir "<pasta_workspace>/documentacao-atualizacao-php"
   ```

### Etapa 7 — Validação Final
1. Confirmar que os 4 arquivos (`2 .md` e `2 .pdf`) existem e possuem tamanho válido no diretório de saída.
2. Executar `git status` no repositório analisado para confirmar que nenhum arquivo temporário ou relatório foi gravado dentro dele.
3. Apresentar ao usuário os links clicáveis para os arquivos gerados e um resumo sucinto das pendências externas que requerem decisão ou alinhamento com a infraestrutura.
