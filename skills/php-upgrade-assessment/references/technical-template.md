# Estrutura Padrão — Análise Técnica e Executiva

Utilizar esta estrutura (em linguagem técnica formal e impessoal) para gerar `analise-tecnica-executiva-php-<sistema>.md`:

```markdown
# Análise Técnica e Executiva — Atualização do PHP (Sistema <Nome>)

**Data:** DD/MM/AAAA *(inspeção de repositório e ambiente produtivo realizada em DD/MM/AAAA)*  
**Destinatários:** Arquitetura, Liderança Técnica, Desenvolvimento PHP, Infraestrutura/DevOps e Segurança da Informação  
**Sistema:** <Nome> (`<identificador-prd>` / `<identificador-hml>`) — <Software/Framework e versão>  
**Endereços:**
- **Produção:** <URL>
- **Pré-Produção:** <URL>

**Vulnerabilidades analisadas:**
- **CVE-XXXX-XXXXX (GHSA-...):** <Descrição objetiva>.

---

## 1. Sumário Executivo
> **Conclusão de Segurança:** <Síntese objetiva de exposição, criticidade da SAPI atual e status EOL>.

| Parâmetro | Resultado do Levantamento |
| :--- | :--- |
| **Versão-alvo recomendada** | <PHP X.Y (`>= X.Y.Z`, EOL DD/MM/AAAA)> |
| **Versão não recomendada** | <Versão com EOL iminente, se aplicável> |
| **Fase 0 — Contenção paliativa imediata** | <Horas e medidas> |
| **Fase 1 — Cenário 1 *(Recomendado)*: ...** | <Horas e dias úteis> — 1 desenvolvedor PHP |
| **Fase 1 — Cenário 2 *(Opcional)*: ...** | <Horas e dias úteis> — 1 desenvolvedor PHP |

---

## 2. Análise das Vulnerabilidades e Recomendações Oficiais (`php.net`)
- Tabela por CVE: Identificador | Descrição Técnica do Vetor | Medida Paliativa (sem atualização) | Correção Definitiva.
- Tabela de Ciclo de Vida das Versões PHP (Branch | Versão Mínima Corrigida | EOL | Recomendação).

---

## 3. Diagnóstico do Repositório e Arquitetura Atual
### 3.1. Empacotamento Docker, Kubernetes e CI/CD
### 3.2. Bibliotecas de Terceiros (Composer ou Embarcadas)
- Tabela: Biblioteca | Versão Atual | Incompatibilidades na Versão-Alvo | Ação Requerida.
### 3.3. Análise Estática do Núcleo PHP
- Quantitativos objetivos obtidos via `scan_php8_compat.py` (funções removidas, deprecations, riscos de `TypeError`, superglobais, `error_reporting`, customizações locais e `$_FILES`).

---

## 4. Evidências da Inspeção em Produção (Somente Leitura)
*(Incluir quando houver URL pública inspecionada; caso contrário, registrar explicitamente que a análise baseou-se apenas no repositório.)*

---

## 5. Plano de Ação e Estimativa de Esforço
### Fase 0 — Contenção Paliativa Imediata (<X a Y horas>)
- Diretivas `php.ini` e regras de borda (WAF/Ingress).
### Fase 1 — Atualização Definitiva para PHP `<X.Y.Z+>`
- Tabela comparativa por etapa técnica (Preparação, Dependências, Adequação do Núcleo, Empacotamento/Infra, Testes de Regressão e Implantação) com total em horas e dias úteis.

---

## 6. Pré-Requisitos Pendentes (Infraestrutura e Área Gestora)
- Checklist objetivo (`- [ ]`) dos itens externos ao repositório necessários antes da virada.

---

## 7. Modelo de Parecer Técnico para o Chamado de Segurança
> Bloco pronto para resposta formal ao chamado, indicando aplicabilidade, impossibilidade de correção na versão EOL, medidas paliativas imediatas e plano definitivo com estimativa.
```
