# GAME SCRIPT V3 — traducción contextual y atribución de voces

**31/12/2026.** Traducción directa JP → ES del corpus íntegro identificado en V2: 4.991 registros traducidos, 90 de maquetación preservados, 5.081 IDs únicos, 582 escenas. Se conservan los 5.080 IDs de V2 y se separan dos comandos ASCII que se habían agrupado.

## Material público
- [Auditoría de cobertura](AUDIT_V3.json)
- [Perfiles de voz](SPEAKER_VOICES.tsv) y [glosario propuesto](GLOSSARY.tsv)
- [Correspondencia de invitados con clases del ejecutable](NPC_GUEST_MAPPING.tsv)
- [Casos de contextualización](CONTEXT_RANGES.tsv)
- [Constructor del máster](prepare.py), [notas de contexto](build_context.py) y [auditoría reproducible](audit_export.py)
- [Verificador de invitados](verify_guest_mapping.py)

## Atribución y traducción
3.709 segmentos por retrato, 6 por autopresentación, 19 por contexto, 18 por clase verificada en el ejecutable, 49 por etiquetas de SCRIPT.DAT. Los 758 segmentos de NPC dinámico se asignan según progreso y contador de turno; no hay identidad fija de persona. Los demás segmentos se clasifican por rol, sistema, selección, texto escrito o voz incierta. 39 perfiles usados. 176 casos de contextualización documentados, 545 IDs textuales anotados. Los marcadores léxicos sin nota específica (547 registros) no prueban referencias culturales.

Se aplicó equivalencia formal y contextual conservando sentido, intenciones, relaciones, sarcasmo, humor, intensidad, condiciones y símbolos. Las romanizaciones y tratamientos del glosario son propuestas revisables.

## Paquete privado
El máster bilingüe completo, bloques de traducción por escena, fuente local, índice cronológico estático y evidencias se entregan en el archivo privado `Phantom_Kingdom_GAME_SCRIPT_ES_V3.zip`. Este repositorio es público: no se incluye el texto íntegro del juego ni sus archivos binarios.

Para regenerar el máster, extraer el ZIP privado, ejecutar sus scripts y consultar README.md del paquete. La auditoría no demuestra reinserción, paginación ni cobertura visual en PPSSPP. Los textos auxiliares/elementos gráficos fuera del corpus TALK no se han traducido en esta fase.
