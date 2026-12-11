param(
    [switch]$UpdateMcp
)

$ErrorActionPreference = "Stop"

Write-Host "Inicializando submódulo mtg-mcp..."
if ($UpdateMcp) {
    git submodule update --init --recursive --remote mtg-mcp
} else {
    git submodule update --init --recursive
}

Write-Host "Creando carpeta data/..."
New-Item -ItemType Directory -Force -Path data | Out-Null
if (-not (Test-Path data\profile.md)) {
    Copy-Item profile.example.md data\profile.md
}

Write-Host "Compilando mtg-mcp.exe..."
go build -C mtg-mcp -o mtg-mcp.exe ./cmd/mtg-mcp

Write-Host "Listo. Binario generado en mtg-mcp\mtg-mcp.exe"
