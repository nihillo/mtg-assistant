---
name: reconcile-deck
description: >-
  Reconcile a physical Commander decklist provided by the user (which may
  include card names in Spanish or other languages) against Moxfield: syncs
  from Moxfield if needed, translates non-English card names to official
  English names via mtg-commander MCP, compares card-by-card, saves the
  normalized English list to data/decks/<slug>/decklist.txt, and reports any
  differences to update on Moxfield. Use when the user provides a physical
  decklist to check synchronization with Moxfield.
---

# Reconciliación de Mazo Real con Moxfield

Comprueba que un mazo físico real está sincronizado con Moxfield, normaliza los nombres al inglés usando `mtg-commander` MCP, actualiza la copia local y lista las diferencias para que puedas actualizar Moxfield.

## Pasos

1. **Identificar el mazo y obtener el estado actual de Moxfield**:
   - Localiza el mazo en `data/decks/` (usando `data/decks/index.md` y `data/decks/<slug>/notes.md`).
   - Llama a `get_moxfield_deck` con la URL o ID del mazo para tener la lista más reciente de Moxfield (si no estaba sincronizada, esto garantiza comparar contra el estado real de Moxfield).

2. **Normalizar al inglés el decklist proporcionado por el usuario**:
   - Parsea cada línea del decklist real (`<cantidad> <nombre>`).
   - Para cada carta cuyo nombre no coincida directamente con una carta en inglés de la lista de Moxfield (o esté en español u otro idioma):
     - Consulta `get_card_details(name="<nombre>")` en `mtg-commander` (acepta nombres en español y otros idiomas y devuelve el nombre oficial en inglés).
     - Si `get_card_details` no la encuentra o es ambigua, usa `search_cards(query='lang:es "<nombre>"')` o `search_cards(query='lang:any "<nombre>"')`.
     - Si aun así no se resuelve, márcala explícitamente como **no reconocida** para que el usuario la revise (no inventes nombres).
   - Unifica el formato a `<cantidad> <Nombre oficial en inglés>` (agrupando tierras básicas repetidas si vienen en líneas separadas).

3. **Comparar carta a carta (Mazo real vs. Moxfield)**:
   - Compara cantidades y nombres (Comandante + Mainboard) entre el decklist real normalizado y la lista obtenida de Moxfield.
   - Presenta un resumen claro con:
     - **Total de cartas** en tu lista real frente a Moxfield (ej. 100 vs. 100).
     - **En tu mazo real, pero NO en Moxfield** (cartas o copias extra que debes **añadir** en Moxfield).
     - **En Moxfield, pero NO en tu mazo real** (cartas o copias que debes **quitar** de Moxfield).
     - Si no hay diferencias, confirma que están 100% sincronizados.

4. **Guardar el decklist real normalizado en local**:
   - Guarda en `data/decks/<slug>/decklist.txt` el **decklist real proporcionado por el usuario**, ya con todos los nombres en inglés: el comandante primero y el resto del mainboard ordenado alfabéticamente por nombre de carta (para facilitar los `git diff`).
   - Actualiza el campo `- **Última actualización en Moxfield**: YYYY-MM-DD` en `data/decks/<slug>/notes.md` con la fecha de `Last Updated` obtenida de `get_moxfield_deck`, y actualiza la sección `## Changelog` registrando la fecha de reconciliación y si quedaron cambios pendientes de subir a Moxfield (conservando intactas las notas estratégicas).
   - Ejecuta `validate_deck` sobre el mainboard (pasando el comandante en `commander` y usando solo la cara frontal en cartas con ` // ` para evitar falsos positivos) para confirmar que la lista real es válida en Commander.
