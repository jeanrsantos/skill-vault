# Skill Vault

Repositório centralizado de **Skills** para o Google Antigravity, estruturado para reuso em múltiplos projetos e ambientes.

## Skills Disponíveis

| Skill | Caminho | Descrição |
| :--- | :--- | :--- |
| `php-upgrade-assessment` | [`skills/php-upgrade-assessment`](./skills/php-upgrade-assessment/SKILL.md) | Levantamento técnico e gerencial para atualização de versões do PHP e resposta a CVEs, com varredura estática automatizada, inspeção somente leitura em produção e geração padronizada de relatórios formais em `.md` e `.pdf` monocromático (P&B). |

---

## Como Utilizar em Outros Projetos

O Antigravity descobre skills automaticamente em dois níveis: **Global** (disponível em todos os projetos da máquina) ou **Workspace** (específico de um projeto, versionado junto ao repositório).

### Opção 1 — Instalação Global (Recomendada para uso pessoal em todos os projetos)

Copie a pasta da skill para o diretório global de configuração do Antigravity (`~/.gemini/config/skills/`):

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Path "$env:USERPROFILE\.gemini\config\skills" -Force | Out-Null
Copy-Item -Path ".\skills\php-upgrade-assessment" -Destination "$env:USERPROFILE\.gemini\config\skills\php-upgrade-assessment" -Recurse -Force
```

**Linux / macOS:**
```bash
mkdir -p ~/.gemini/config/skills
cp -r ./skills/php-upgrade-assessment ~/.gemini/config/skills/php-upgrade-assessment
```

*(Opcional no Windows com permissão de link simbólico / Modo Desenvolvedor: criar um symlink para manter a cópia global sempre sincronizada com o `git pull` deste repositório.)*

### Opção 2 — Instalação por Projeto (Compartilhada com a equipe via Git)

Copie a pasta da skill para `.agents/skills/` na raiz do repositório do projeto-alvo:

**Windows (PowerShell):**
```powershell
New-Item -ItemType Directory -Path "<caminho-do-projeto>\.agents\skills" -Force | Out-Null
Copy-Item -Path ".\skills\php-upgrade-assessment" -Destination "<caminho-do-projeto>\.agents\skills\php-upgrade-assessment" -Recurse -Force
```

### Como Acionar no Chat

Após a instalação, basta iniciar uma nova conversa no projeto desejado informando o contexto (CVEs, versão atual do PHP, caminho do repositório e URL de produção/homologação, se houver), por exemplo:

> *"Use a skill `php-upgrade-assessment` para avaliar o esforço de atualização do PHP deste repositório em relação às CVEs X e Y. URL de produção: https://..."*
