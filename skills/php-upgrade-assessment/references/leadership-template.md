# Estrutura Padrão — Relatório Gerencial (Liderança)

Utilizar esta estrutura (em linguagem institucional formal, concisa e voltada à tomada de decisão, sem jargão excessivo de código) para gerar `resumo-lideranca-atualizacao-php-<sistema>.md`:

```markdown
# Relatório Gerencial — Atualização do PHP (Sistema <Nome>)

**Data:** DD/MM/AAAA  
**Sistema:** <Nome> (Ambientes de Produção e Pré-Produção)  
**Assunto:** Avaliação de risco, estratégia de remediação e estimativa de esforço referentes às vulnerabilidades críticas de PHP (`<CVEs>`)

---

## 1. Sumário Executivo
- **Diagnóstico:** versão atual, status EOL e risco de segurança.
- **Necessidade de atualização de versão:** impossibilidade de patch oficial na versão vigente e versão-alvo recomendada.
- **Contenção paliativa imediata:** prazo em horas e impacto aos usuários.
- **Estimativa recomendada:** prazo em dias úteis/horas e alocação.

---

## 2. Criticidade e Definição da Versão-Alvo
- Severidade na arquitetura vigente.
- Critério objetivo de seleção da versão do PHP (descartando versões com EOL iminente).

---

## 3. Fatores Mitigadores Identificados
- Pontos concretos levantados no código e em produção que reduzem risco, escopo ou tempo de homologação.

---

## 4. Estratégia de Remediação e Comparativo de Cenários
### Fase 0 — Contenção Paliativa Imediata *(Esforço: X a Y horas)*
### Fase 1 — Atualização Definitiva *(Comparativo para Deliberação)*
- Tabela comparativa (Critério: Prazo/Esforço, Risco operacional, Remediação das CVEs, Sustentabilidade futura) entre Cenário 1 *(Recomendado)* e Cenário 2 *(quando aplicável)*.
> **Recomendação:** Direcionamento claro e objetivo.

---

## 5. Impacto Operacional e Governança
- Serviços públicos/integrações que exigem regressão, estratégia de janela controlada/rollback e eventuais achados complementares de segurança.

---

## 6. Deliberações e Alinhamentos Pendentes
1. Autorização da Fase 0.
2. Definição do cenário e alocação.
3. Pontos operacionais a confirmar com Infraestrutura/Sustentação e Área Gestora.

---

## 7. Texto de Referência para Reporte Institucional
> Parágrafo executivo pronto para reporte à Segurança da Informação ou Diretoria.
```
