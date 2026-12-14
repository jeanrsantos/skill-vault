---
name: formal-md-to-pdf
description: >-
  Converts Markdown documents or generated analyses into formal, monochrome
  (black-and-white) A4 PDF files while preserving the original .md files in a
  dedicated output directory. Use when the user asks to export or convert
  Markdown to formal/B&W PDF, keep both .md and .pdf versions in a separate
  folder, or standardize reports with formal institutional tone and print-ready
  black-and-white formatting.
---

# Formal Markdown to PDF (Monochrome / B&W)

Procedimento padronizado e agnóstico de agente para estruturar ou revisar documentos em Markdown com tom institucional formal e gerar versões **`.pdf` monocromáticas (preto e branco, formato A4)** preservando os arquivos **`.md`** originais em um diretório dedicado.

## Regras de Formatação e Organização

1. **Preservação de ambos os formatos:** Sempre manter a versão `.md` e gerar a versão `.pdf` correspondente com o mesmo nome-base no mesmo diretório de saída.
2. **Diretório separado:** Salvar os arquivos em uma pasta dedicada (ex.: `documentacao/` ou nome solicitado pelo usuário), **fora** de repositórios Git de código-fonte, salvo se o usuário solicitar explicitamente versioná-los.
3. **Tom institucional formal (quando redigir ou revisar o conteúdo):**
   - Utilizar linguagem padrão, objetiva, impessoal e técnica.
   - Evitar tom conversacional, expressões informais ou títulos chamativos (ex.: evitar *"Situação em 30 Segundos"*, *"Por que é Urgente"*, *"Boas Notícias"*).
   - Preferir títulos padronizados como *"Sumário Executivo"*, *"Diagnóstico"*, *"Análise Técnica"*, *"Comparativo de Cenários"*, *"Deliberações Pendentes"* e *"Conclusão"*.
4. **Tema visual do PDF:** Monocromático formal (preto, branco e tons neutros de cinza), papel A4, margens adequadas para impressão, tabelas com cabeçalho repetido entre páginas e blocos sem quebra abrupta.

---

## Procedimento

### 1. Preparar o diretório de saída e os arquivos `.md`
- Criar o diretório de saída solicitado (ou uma pasta dedicada no workspace, fora do repositório Git do projeto).
- Salvar ou mover os arquivos `.md` finais para esse diretório, revisando o texto para garantir o padrão formal quando aplicável.

### 2. Renderizar os PDFs monocromáticos
Executar o script auxiliar `./scripts/render_formal_pdf.py` (requer Python 3 e Google Chrome, Chromium ou Microsoft Edge instalado no ambiente):

- **Converter todos os arquivos `.md` de um diretório:**
  ```bash
  python ./scripts/render_formal_pdf.py --dir "<caminho_do_diretorio>"
  ```
- **Converter um arquivo específico:**
  ```bash
  python ./scripts/render_formal_pdf.py "<caminho/arquivo.md>" "<caminho/arquivo.pdf>"
  ```

### 3. Validar a entrega
1. Confirmar que cada `.md` no diretório de saída possui seu `.pdf` correspondente com tamanho válido (`> 0 bytes`).
2. Se houver um repositório Git no workspace, verificar que nenhum arquivo temporário ou gerado foi gravado indevidamente dentro dele.
3. Informar ao usuário o caminho do diretório e listar os pares `.md` e `.pdf` gerados.
