# MTG Commander Workspace (Antigravity + `mtg-mcp`)

Espacio de trabajo para gestionar, validar y analizar mazos de **Magic: The Gathering (Commander)** con Antigravity y el servidor MCP [`mtg-mcp`](https://github.com/nathanmartins/mtg-mcp).

## Estructura

- `GEMINI.md` y `.agents/skills/`: instrucciones y skills del agente (`sync-moxfield`, `reconcile-deck`, `evaluate-card`).
- `mtg-mcp/`: submódulo de terceros con el servidor MCP.
- `data/`: datos personales del usuario (`data/decks/`, etc.). Ignorada por este repositorio para que puedas usarla como carpeta normal o como tu propio repositorio Git privado.

## Requisitos previos

- **Git**
- **Go** (para compilar `mtg-mcp`)
- **Make** (solo Linux y macOS)

---

## Instalación por sistema operativo

### Linux

```bash
git clone --recursive <URL-DE-ESTE-REPO>
cd mtg
make setup
```

Esto inicializa el submódulo `mtg-mcp`, crea `data/` y compila el binario `mtg-mcp/mtg-mcp`.

Para actualizar `mtg-mcp` más adelante:

```bash
make update-mcp
```

---

### macOS

Requiere tener instaladas las *Xcode Command Line Tools* (`xcode-select --install`) para disponer de `git` y `make`.

```bash
git clone --recursive <URL-DE-ESTE-REPO>
cd mtg
make setup
```

> **Nota para Apple Silicon (M1/M2/M3/M4)**: el `Makefile` de `mtg-mcp` compila por defecto para `GOARCH=amd64` (funciona mediante Rosetta). Si prefieres binario nativo ARM64, compila directamente con:
> ```bash
> go build -C mtg-mcp -o mtg-mcp ./cmd/mtg-mcp
> ```

---

### Windows

#### Opción A: Windows nativo (PowerShell)

1. Clona el repositorio e inicializa el entorno:

```powershell
git clone --recursive <URL-DE-ESTE-REPO>
cd mtg
.\setup.ps1
```

*(Si PowerShell bloquea la ejecución de scripts locales, ejecuta primero `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.)*

Para actualizar `mtg-mcp` más adelante:

```powershell
.\setup.ps1 -UpdateMcp
```

#### Opción B: WSL (Windows Subsystem for Linux)

Sigue exactamente los mismos pasos que en **Linux** (`make setup`).

---

## Configurar el servidor MCP en Antigravity

Añade el servidor `mtg-commander` en `~/.gemini/config/mcp_config.json` (en Windows: `%USERPROFILE%\.gemini\config\mcp_config.json`):

**Linux / macOS:**

```json
{
  "mcpServers": {
    "mtg-commander": {
      "command": "/ruta/absoluta/a/mtg/mtg-mcp/mtg-mcp",
      "args": []
    }
  }
}
```

**Windows:**

```json
{
  "mcpServers": {
    "mtg-commander": {
      "command": "C:\\ruta\\absoluta\\a\\mtg\\mtg-mcp\\mtg-mcp.exe",
      "args": []
    }
  }
}
```

*(Si usas VS Code nativo con `.vscode/mcp.json`, en Windows cambia `"command"` a `"${workspaceFolder}/mtg-mcp/mtg-mcp.exe"`).*

---

## Gestión opcional de `data/` con Git

Si quieres versionar tus mazos y datos personales en un repositorio privado separado:

```bash
cd data
git init
git add .
git commit -m "Initial decks"
```
