# MTG Assistant

Espacio de trabajo personal para mantener, analizar y mejorar mazos de **Magic: The Gathering**.

## Formato principal
- Todos los mazos mantenidos en este repositorio son de **Commander (EDH)**.
- Consultas puntuales sobre **Standard** son posibles, pero no se mantienen listas de este formato aquí.

## Arquitectura híbrida (Moxfield + Git local)
- **Moxfield** actúa como origen remoto / interfaz visual para editar y compartir mazos.
- **`data/`** almacena los datos personales del usuario (ignorada por el repositorio principal):
  - `data/profile.md`: perfil del jugador (usuario de Moxfield y preferencias personales).
  - `data/decks/index.md`: inventario general de mazos.
  - `data/decks/<slug-del-mazo>/decklist.txt`: lista de cartas siempre en **inglés** (formato compatible con `validate_deck`).
  - `data/decks/<slug-del-mazo>/notes.md`: comandante, plan de victoria, *bracket* / *power level*, presupuesto, cartas en *considering*, `Última actualización en Moxfield` (actualizar siempre que se compruebe o sincronice con Moxfield) e historial de cambios.

## Uso obligatorio del servidor MCP (`mtg-commander`)
- **No inventes ni confíes solo en memoria** para texto Oracle, reglas, legalidad o precios.
- Usa siempre las herramientas de `mtg-commander`:
  - Cartas y reglas: `get_card_details`, `search_cards`, `get_card_rulings`, `get_rule`, `get_glossary_term`.
  - Legalidad y validación: `check_commander_legality`, `validate_deck`, `get_banned_list`.
  - Precios: `get_card_price` (priorizar EUR salvo que se pida otra divisa).
  - Moxfield / Archidekt / EDHREC: `get_moxfield_deck`, `get_moxfield_user_decks`, `get_edhrec_recommendations`, `get_edhrec_combos`.

## Idioma
- Responde siempre en **español**, manteniendo los nombres oficiales de cartas y términos técnicos estándar de MTG cuando sea más claro (ej. *ramp*, *card draw*, *board wipe*, *color identity*).
