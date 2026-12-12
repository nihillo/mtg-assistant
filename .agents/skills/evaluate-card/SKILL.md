---
name: evaluate-card
description: >-
  Evaluate whether one or more candidate Magic: The Gathering cards fit into one
  or more local Commander decks in data/decks/, checking color identity, legality,
  duplicates, rulings, EUR price, EDHREC synergy/combos, and recommending the
  best card to cut. Use when the user asks whether to add or include a card in a deck.
---

# Evaluación de Cartas para Mazos de Commander

Analiza de forma rigurosa si una o varias cartas candidatas encajan en un mazo concreto (o en cuál de los mazos de `data/decks/` encajan mejor) y determina cuál sería la carta más indicada para sustituir.

## Pasos

1. **Resolver y verificar la carta vía `mtg-commander` MCP**:
   - Si el nombre viene en español u otro idioma, resuelve el nombre oficial en inglés con `get_card_details` (o `search_cards` si es ambiguo).
   - Obtén texto Oracle, coste de maná (CMC), tipos e identidad de color con `get_card_details`.
   - Comprueba legalidad en Commander con `check_commander_legality`. Si es ilegal o está baneada, descártala de inmediato.
   - Consulta su precio con `get_card_price` (priorizando la divisa de `data/profile.md`, por defecto EUR).
   - Si tiene interacciones complejas o dudas de reglas, consulta `get_card_rulings`.

2. **Cargar contexto del usuario y del mazo (o mazos)**:
   - Lee `data/profile.md` (si existe) para respetar preferencias globales (divisa, presupuesto habitual).
   - Si el usuario indicó un mazo, lee `data/decks/<slug>/notes.md` (estrategia, *bracket* / *power level*, presupuesto específico, restricciones, *considering*) y `data/decks/<slug>/decklist.txt`.
   - Si el usuario **no** indicó mazo, consulta `data/decks/index.md` y filtra los mazos compatibles por **identidad de color** para evaluarla en los candidatos válidos.
   - Comprueba que la carta **no esté ya en `decklist.txt`** (regla singleton de Commander, salvo cartas con texto que permita múltiples copias o tierras básicas). Si ya está incluida, indícalo y detén la evaluación para ese mazo.

3. **Analizar rol, curva de maná y sinergia**:
   - Clasifica la carta candidata en su **rol principal** (y secundario si aplica): *ramp*, *card draw*, *targeted removal*, *board wipe*, *protección*, *motor de sinergia*, *wincon* o *tierra*.
   - Evalúa su impacto en la **curva de maná** (CMC) y si encaja en el presupuesto y *power level* definidos en `notes.md`.
   - Consulta `get_edhrec_recommendations` y `get_edhrec_combos` para el comandante del mazo con el fin de detectar sinergias probadas o combos nuevos con cartas ya presentes en `decklist.txt`.

4. **Elegir la carta más indicada para sacar (si encaja)**:
   - Agrupa las cartas del `decklist.txt` actual por rol funcional y coste de maná.
   - Selecciona **1 corte principal recomendado** (y **1–2 alternativas secundarias**) siguiendo esta prioridad:
     1. **Upgrade directo**: una carta del mazo que cumple exactamente la misma función pero con mayor coste de maná, menos flexibilidad o menor impacto.
     2. **Mismo rol, menor sinergia**: una carta del mismo rol que la candidata que aporta menos al plan de victoria o al comandante descritos en `notes.md`.
     3. **Mejora de curva o saturación de rol**: si un rol está sobrerrepresentado o hay cartas de CMC alto con impacto bajo frente a la nueva inclusión.
   - Evita recomendar sacar tierras salvo que la carta candidata sea también una tierra (o MDFC) o el mazo tenga exceso claro de tierras.

5. **Formato de respuesta**:
   - **Veredicto**: *Incluir* / *Situacional (meta-dependiente)* / *No incluir*, junto con el **precio aproximado en EUR**.
   - **Encaje en el mazo**: rol que aporta, impacto en la curva, y sinergias o combos detectados.
   - **Cambio recomendado**:
     - **Entra**: `1 <Carta candidata>`
     - **Sale (recomendación principal)**: `1 <Carta actual>` — motivo concreto (rol, curva, sinergia).
     - **Alternativas de corte**: 1–2 opciones adicionales con breve justificación.

6. **Aplicar el cambio (solo tras confirmación del usuario)**:
   - Si el usuario confirma que quiere hacer el cambio:
     - Actualiza `data/decks/<slug>/decklist.txt` manteniendo al comandante primero y el mainboard ordenado alfabéticamente.
     - Registra el cambio en `## Changelog` de `data/decks/<slug>/notes.md`.
     - Ejecuta `validate_deck` (usando solo la cara frontal en cartas con ` // `) para verificar que el mazo sigue teniendo 100 cartas y es válido en Commander.
