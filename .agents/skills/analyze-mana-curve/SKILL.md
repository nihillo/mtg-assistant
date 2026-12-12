---
name: analyze-mana-curve
description: >-
  Analyze the mana curve, land count, color pip vs. mana source balance, and
  exact hypergeometric draw probabilities of a Commander decklist using a
  deterministic Python 3 script, then interpret the numbers strategically.
  Use when the user asks to evaluate, review, or optimize a deck's mana curve
  or mana base.
---

# Análisis de Curva de Maná y Base de Maná

Evalúa de forma exacta la curva de maná, proporción de tierras, equilibrio de colores y probabilidades de mano inicial de un mazo de Commander en `data/decks/<slug>/`.

## Pasos

1. **Localizar el mazo**:
   - Lee `data/decks/index.md`, `data/decks/<slug>/notes.md` y verifica la ruta a `data/decks/<slug>/decklist.txt`.

2. **Ejecutar el cálculo determinista (`mana_curve.py`)**:
   - Ejecuta el script Python 3 (solo biblioteca estándar) para obtener todas las métricas exactas sin hacer cálculos manuales:
     ```bash
     python3 .agents/skills/analyze-mana-curve/scripts/mana_curve.py data/decks/<slug>/decklist.txt
     ```
   - Si el entorno no tiene acceso directo a red para consultar Scryfall desde el script, obtén los metadatos necesarios mediante `mtg-commander` MCP o pasa un archivo temporal con `--cards-json`.

3. **Interpretar los datos en el contexto de Commander**:
   - **Tierras y probabilidades**: En Commander casual/midrange (100 cartas), lo habitual son **35–38 tierras** según el CMC medio y la cantidad de *ramp*. Revisa `P(2–4 tierras en mano inicial)` y `P(≥3 tierras en turno 3)`.
   - **Curva de maná y CMC medio**:
     - Ten en cuenta factores que el CMC bruto no refleja: **reductores de coste** (ej. *Warden of Evos Isle*, *Watcher of the Spheres*), **costes alternativos** (ej. *Sephara, Sky's Blade*), *Flashback*, *Cycling*, *X-spells* y **piedras de maná / ramp**.
     - Señala cuellos de botella (p. ej. acumulación excesiva en CMC 3–4 o demasiadas cartas de CMC 6+).
   - **Equilibrio de colores (*Pips* vs. Fuentes)**:
     - Compara el `% de pips` de cada color con el `% de fuentes en tierras`. Si un color exige un 45% de *pips* pero solo tiene un 35% de fuentes, recomienda ajustar tierras básicas o duales.
   - **Tierras que entran giradas**:
     - Identifica si hay demasiadas *taplands* que frenen el desarrollo de los primeros turnos.

4. **Formato de respuesta**:
   - Presenta la tabla/resumen numérico exacto obtenido del script.
   - Añade el diagnóstico estratégico (fortalezas, cuellos de botella y matices de *ramp*/reductores).
   - Propón **2–4 recomendaciones concretas** (número de tierras, ajustes de colores o recortes en costes altos) alineadas con `notes.md`.
