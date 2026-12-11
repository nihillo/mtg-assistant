---
name: evaluate-card
description: >-
  Evaluate whether one or more candidate Magic: The Gathering cards fit into one
  or more local Commander decks in data/decks/, checking color identity, legality,
  rulings, EUR price, synergy, and suggesting concrete cuts. Use when the user
  asks whether to add or include a card in a deck.
---

# Evaluación de Cartas para Mazos de Commander

Analiza de forma rigurosa si una o varias cartas candidatas mejoran un mazo concreto (o cuál de los mazos en `data/decks/` es el mejor destino).

## Pasos

1. **Verificar la carta vía `mtg-commander` MCP**:
   - Llama a `get_card_details` para obtener texto Oracle exacto, coste de maná, tipos e identidad de color.
   - Llama a `check_commander_legality` para confirmar que es legal en Commander.
   - Llama a `get_card_price` para conocer su precio aproximado (EUR).
   - Si tiene interacciones complejas o dudas de reglas, consulta `get_card_rulings`.
2. **Leer el contexto del mazo local**:
   - Consulta `data/profile.md` si existe para respetar tus preferencias globales (divisa, presupuesto habitual).
   - Lee `data/decks/<slug>/notes.md` (estrategia, *bracket*, presupuesto específico, restricciones) y `data/decks/<slug>/decklist.txt`.
   - Comprueba primero la **identidad de color** respecto al comandante. Si no encaja, descártala de inmediato explicando el motivo.
3. **Evaluar encaje y sinergia**:
   - Analiza qué rol cumple (ramp, robo, removal, wincon, pieza de sinergia, tierra).
   - Evalúa su impacto en la curva de maná y si respeta el presupuesto/power level de `notes.md`.
4. **Proponer cortes concretos**:
   - Si recomiendas incluirla, sugiere **1-3 cartas candidatas a salir** del `decklist.txt` actual (idealmente del mismo rol o mayor coste de maná con menor impacto) justificando el cambio.
5. **Formato de respuesta**:
   - Veredicto claro (*Incluir*, *Situacional / Meta-dependiente* o *No incluir*), coste en EUR, pros/contras y cortes sugeridos.
