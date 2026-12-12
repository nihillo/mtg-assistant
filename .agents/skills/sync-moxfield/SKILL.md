---
name: sync-moxfield
description: >-
  Synchronize one or all Commander decks from Moxfield into the local data/decks/
  directory, updating decklist.txt, preserving notes.md, and refreshing data/decks/index.md.
  Use when the user asks to import, sync, or update decks from Moxfield.
---

# Sincronización de Mazos desde Moxfield

Importa o actualiza mazos públicos de Moxfield en `data/decks/<slug>/` usando el servidor MCP `mtg-commander`.

## Pasos

1. **Obtener los mazos**:
   - Si el usuario da una URL o ID de mazo concreto, llama a `get_moxfield_deck`.
   - Si quiere sincronizar todos sus mazos, consulta el nombre de usuario en `data/profile.md` (si no lo indicó explícitamente en el mensaje), llama primero a `get_moxfield_user_decks` y luego a `get_moxfield_deck` para cada mazo de formato Commander.
2. **Normalizar carpeta**:
   - Usa un slug en minúsculas y con guiones para `data/decks/<slug>/` (ej. `atraxa-superfriends`).
3. **Escribir `data/decks/<slug>/decklist.txt`**:
   - Incluye primero la sección de comandante(s) y después el mainboard en formato estándar (`1 Nombre de Carta`) ordenado alfabéticamente por nombre de carta, compatible con `validate_deck`.
   - Si había una versión previa, resume qué cartas han entrado y salido respecto al archivo anterior.
4. **Crear o conservar `data/decks/<slug>/notes.md`**:
   - Si no existe, créalo con: comandante, enlace a Moxfield, `Última actualización en Moxfield` (fecha `YYYY-MM-DD` de `Last Updated` devuelta por `get_moxfield_deck`), identidad de color, espacio para *Bracket / Power Level*, plan de victoria, presupuesto y un *Changelog* con la fecha de importación.
   - Si ya existe, **no sobrescribas** las notas estratégicas del usuario; actualiza siempre el campo `- **Última actualización en Moxfield**: YYYY-MM-DD` con la fecha actual de Moxfield y añade una entrada en el *Changelog* si hubo cambios en la lista.
5. **Actualizar `data/decks/index.md`**:
   - Añade o actualiza la fila del mazo en la tabla resumen.
6. **Validación**:
   - Ejecuta `validate_deck` pasando el comandante en el parámetro `commander` y las 99 cartas del mainboard en `decklist` (en cartas con ` // `, usa solo el nombre de la cara frontal para evitar falsos positivos). Reporta cualquier aviso de legalidad o identidad de color.
