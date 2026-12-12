---
name: evaluate-batch
description: >-
  Evaluate a list of candidate Magic: The Gathering cards together as a closed
  set against a local Commander deck in data/decks/. Uses parallel subagents
  (following evaluate-card) and an orchestrator to decide which cards enter,
  which do not, and assign unique 1-to-1 cuts without duplicate outgoing cards.
  Use when the user asks to evaluate multiple cards together for a deck.
---

# Evaluación Conjunta de Lote de Cartas (Conjunto Cerrado)

Evalúa una lista de cartas candidatas en conjunto frente a un mazo concreto de `data/decks/<slug>/`, decidiendo cuáles entran, cuáles no y asignando **un corte único e irrepetible** por cada carta entrante.

## Pasos

### 1. Preparar el contexto del mazo (Orquestador)
- Lee `data/profile.md` (si existe), `data/decks/<slug>/notes.md` y `data/decks/<slug>/decklist.txt`.
- Opcionalmente, ejecuta `analyze-mana-curve` (`mana_curve.py`) para tener la referencia exacta de tierras, CMC medio y huecos débiles en la curva actual.

### 2. Evaluar cada carta en paralelo (Subagentes)
- Lanza **1 subagente por carta candidata** en paralelo (por ejemplo con `invoke_subagent` usando `TypeName: "self"` para que herede acceso a `mtg-commander` MCP; si el asistente actual no soporta subagentes, evalúa secuencialmente aplicando el mismo formato).
- Cada subagente sigue la lógica de `evaluate-card` (nombre oficial, `get_card_details`, `check_commander_legality`, `get_card_price` en EUR, `get_card_rulings`, identidad de color, comprobación de duplicados en `decklist.txt`, rol, CMC y sinergias/combos).
- Cada subagente debe devolver un bloque estructurado con:
  - **Carta**: nombre oficial en inglés, CMC, rol principal y precio en EUR.
  - **Veredicto**: `Incluir` / `Situacional` / `No incluir` y **prioridad de impacto** (`Alta`, `Media`, `Baja`), con justificación breve.
  - **Candidatas a corte (3–5 opciones ordenadas)**: lista priorizada de cartas actuales de `decklist.txt` que podrían salir por esta carta, indicando el motivo de cada una (mismo rol, curva, menor sinergia). Esto evita bloqueos cuando varias cartas entrantes compiten por el mismo corte.

### 3. Reconciliar el conjunto cerrado (Orquestador)
Una vez recibidos todos los resultados, el orquestador resuelve el lote completo sin colisiones:
1. **Separar cartas descartadas**: aparta inmediatamente las que sean ilegales, fuera de identidad de color, ya presentes en `decklist.txt` o con veredicto `No incluir` (explicando el motivo de cada una).
2. **Ordenar las candidatas viables**: ordena las cartas con veredicto `Incluir` (y luego `Situacional`, si procede) de mayor a menor impacto/sinergia real en el mazo.
3. **Asignación única 1-a-1 (sin cortes repetidos)**:
   - Recorre las candidatas ordenadas y asigna a cada una **su mejor corte disponible** que no haya sido asignado ya a otra carta del lote.
   - Si su corte #1 ya fue tomado, pasa al #2, #3, etc.
   - Si para una carta ya **no queda ningún corte libre que realmente mejore al mazo** (sin romper el mínimo de tierras, *ramp*, *removal* o *card draw*), **no la incluyas**: muévela a la lista de descartadas/en espera explicando que no hay corte justificable disponible.
4. **Verificar coherencia global del lote**:
   - Comprueba que el conjunto final mantiene equilibrados el número de tierras, la curva de maná y los roles esenciales, y suma el **coste total estimado en EUR** de las cartas que entran.

### 4. Formato de respuesta
1. **Resumen de decisiones**: cuántas cartas entran y cuántas se quedan fuera.
2. **Cambios aprobados (conjunto cerrado 1 a 1)**: tabla con `Entra` | `Sale` | `Rol` | `CMC` | `Precio (EUR)` | `Motivo` (garantizando que ninguna carta saliente aparece más de una vez).
3. **Cartas que NO entran**: lista con el motivo concreto (identidad, duplicado, coste/sinergia insuficiente, o falta de corte libre justificable).
4. **Impacto global del lote**: variación estimada de curva/roles y coste total en EUR.

### 5. Aplicar el lote (solo tras confirmación del usuario)
- Si el usuario confirma los cambios:
  - Actualiza `data/decks/<slug>/decklist.txt` en una sola pasada (comandante primero y mainboard ordenado alfabéticamente).
  - Registra el lote completo en `## Changelog` de `data/decks/<slug>/notes.md`.
  - Ejecuta `validate_deck` (usando solo la cara frontal en cartas con ` // `) para confirmar que el mazo resultante tiene 100 cartas y es válido en Commander.
