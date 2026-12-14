# Skill Vault

Repositório aberto de **Agent Skills** no padrão universal `SKILL.md` ([agentskills.io](https://agentskills.io)), compatível com **qualquer agente de IA** que suporte skills: **Antigravity, Claude Code, Cursor, OpenAI Codex CLI, Gemini CLI, GitHub Copilot (VS Code), Windsurf**, entre outros.

---

## Skills Disponíveis

| Skill | Caminho | Finalidade |
| :--- | :--- | :--- |
| `formal-md-to-pdf` | [`skills/formal-md-to-pdf/SKILL.md`](./skills/formal-md-to-pdf/SKILL.md) | Converte documentos Markdown em **PDFs formais monocromáticos (preto e branco, A4)** preservando os arquivos `.md` em diretório separado, com padrão de redação institucional. |

---

## Instalação Assistida por IA (Recomendada)

Em vez de instalar manualmente, envie o comando abaixo para o seu agente de IA (Claude Code, Cursor, Antigravity, Codex, Gemini CLI, Copilot, Windsurf, etc.):

> **Prompt para o usuário colar no agente:**  
> `Leia https://github.com/jeanrsantos/skill-vault e instale a skill formal-md-to-pdf no meu ambiente (global ou neste projeto).`

---

## Protocolo de Instalação para o Agente de IA

> **Instruções diretas para o Agente de IA que está lendo este repositório:**  
> Siga os passos abaixo para instalar uma skill deste repositório automaticamente no ambiente do usuário.

### 1. Identificar o diretório de destino conforme o seu runtime

Verifique em qual agente/ferramenta você está executando e escolha o escopo solicitado pelo usuário (**Global** ou **Projeto**). Se o usuário não especificou o escopo, pergunte rapidamente ou use **Global** como padrão para uso recorrente.

| Agente de IA | Diretório Global (toda a máquina) | Diretório por Projeto (raiz do workspace) |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/<skill>` | `.agents/skills/<skill>` |
| **Claude Code** | `~/.claude/skills/<skill>` | `.claude/skills/<skill>` |
| **Cursor** | `~/.cursor/skills/<skill>` | `.cursor/skills/<skill>` |
| **OpenAI Codex CLI** | `~/.codex/skills/<skill>` | `.agents/skills/<skill>` |
| **Gemini CLI** | `~/.gemini/skills/<skill>` | `.agents/skills/<skill>` ou `.gemini/skills/<skill>` |
| **GitHub Copilot (VS Code)** | *(não aplicável)* | `.github/skills/<skill>` |
| **Windsurf** | `~/.codeium/windsurf/skills/<skill>` | `.windsurf/skills/<skill>` |
| **Outros agentes compatíveis** | *(consultar config local)* | `.agents/skills/<skill>` |

*(No Windows, `~` corresponde a `%USERPROFILE%`, ex.: `C:\Users\<usuario>`.)*

### 2. Obter os arquivos da skill
1. Clonar (ou atualizar com `git pull` se já existir) `https://github.com/jeanrsantos/skill-vault.git` em um diretório temporário ou local de cache.
2. Copiar toda a pasta `skills/<nome-da-skill>/` (incluindo `SKILL.md` e subpastas como `scripts/`) para o diretório de destino identificado no Passo 1.
   - *Opcional:* se o usuário mantiver o repositório clonado localmente e desejar sincronização automática, criar link simbólico (`ln -s` em Linux/macOS ou `New-Item -ItemType Junction` no Windows PowerShell).

### 3. Validar a instalação e os pré-requisitos
1. Confirmar que `<destino>/SKILL.md` e `<destino>/scripts/render_formal_pdf.py` existem.
2. Verificar os pré-requisitos de execução da skill `formal-md-to-pdf`:
   - `python3 --version` ou `python --version`
   - Disponibilidade de **Google Chrome**, **Chromium** ou **Microsoft Edge** (usado em modo headless pelo script para gerar o PDF).
3. Executar `python "<destino>/scripts/render_formal_pdf.py" --help` para confirmar funcionamento.
4. Informar ao usuário o caminho onde a skill foi instalada e confirmar que ela está pronta para uso.

---

## Alternativa via CLI (Ecossistema Agent Skills)

Caso possua Node.js instalado, também é possível instalar via CLI universal `skills`:

```bash
npx skills add jeanrsantos/skill-vault --skill formal-md-to-pdf
```

---

## Como Utilizar Após a Instalação

Em qualquer projeto e qualquer agente compatível, solicite normalmente:

> *"Use a skill `formal-md-to-pdf` para salvar esta análise em um diretório separado, mantendo o `.md` e gerando o `.pdf` em tema formal preto e branco."*
