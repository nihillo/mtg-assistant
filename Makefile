.PHONY: setup update-mcp build-mcp help

## help: Muestra los comandos disponibles
help:
	@echo "Comandos disponibles:"
	@echo "  make setup       - Inicializa el submódulo mtg-mcp y compila el binario"
	@echo "  make build-mcp   - Compila el binario mtg-mcp/mtg-mcp"
	@echo "  make update-mcp  - Actualiza el submódulo mtg-mcp y recompila el binario"

## setup: Inicializa el submódulo, crea data/ y compila mtg-mcp
setup:
	git submodule update --init --recursive
	mkdir -p data
	[ -f data/profile.md ] || cp profile.example.md data/profile.md
	$(MAKE) build-mcp

## build-mcp: Compila el servidor MCP
build-mcp:
	$(MAKE) -C mtg-mcp build

## update-mcp: Trae los últimos cambios de mtg-mcp y recompila
update-mcp:
	git submodule update --remote mtg-mcp
	$(MAKE) build-mcp
