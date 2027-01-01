# Auditoría V2 — Game Script de Phantom Kingdom Portable JP
31 de diciembre de 2026. Edición japonesa aportada; ejecutable de PPSSPP CRC b4df4ad8. Esta carpeta contiene únicamente índices, hechos técnicos y mapeo de personajes: no contiene diálogos originales, ISO, ejecutable ni recursos binarios.

## Resultado reproducible
- 5.008 registros de diálogo/script, 5.080 segmentos no vacíos (incluyen 88 segmentos de espacios). Se conservaron los 5.074 IDs de V1 y se añadieron 6.
- TALK: 1.207 registros, 4.136 segmentos; PEOPLETALK: 339 y 781; TOWNTALK: 57 y 104; SCRIPT: 3.405 y 59.
- SCRIPT: 993.791 bytes de payload analizados; 125.993 instrucciones, 9.342 bloques condicionales, 145 códigos de operación usados. La tabla del ejecutable registra 157 handlers (más un código de salto por defecto observado). Las instrucciones se delimitaron según su longitud real, no mediante búsqueda de texto. Los 59 comandos 0x32 contienen cadenas directas. Esto no implica conocer la semántica de todos los handlers.
- Todas las secuencias largas CP932 de las cuatro tablas quedaron cubiertas. El marcador 01 final de PEOPLETALK no tiene bytes de texto; está registrado como anomalía.
- EBOOT: 791 entradas de posible texto, 628 respaldadas por referencias del desensamblado y 163 candidatas sin referencia. BOOT.BIN es cero; el EBOOT original se descifró con PPSSPP.
- 3.808 entradas PSPFS; 1.538 bloques YKCMP válidos, sin errores de descompresión, incluyendo los bloques repartidos entre partes START2. 4.623 textos auxiliares: 3.692 campos estructurados y 931 candidatos NAME.DAT.
- 12.936 referencias de comandos a otros IDs o flags; los operandos de SCRIPT que puedan ser variables se marcan como tales.
- Retratos TALK: 3.406 segmentos con asociación única en CHAR.DAT, 365 con identificación contextual, 5 con rol explícito; 8 ambiguos; 219 sin retrato/especiales, 36 sin indicación y 97 elecciones. NPC y ciudad se etiquetan por ID/variante y son dinámicos; no se inventan nombres.

## Organización
Los archivos GAME_SCRIPT_INDEX_* son el índice cronológico dividido por fuente y cantidad de filas. SCENE_INDEX_* incluye todos los registros con flags y contextos, incluidos los registros sin texto. REFERENCE_INDEX_* preserva llamadas y flags. ENDING_ROUTES.tsv contiene la bifurcación comprobada por las condiciones de escena 950 y los desenlaces 907–912. SPEAKER_INDEX.tsv reúne IDs de retratos y evidencia. Los nueve capítulos de la historia principal, introducción de tutoriales, eventos opcionales, ayuda, NPC, ciudad y cuatro capítulos de Petta son grupos separados; la ordenación interna usa IDs y las dependencias conocidas. Los eventos opcionales no tienen necesariamente una cronología lineal.

## Regeneración local
Con PPSSPPHeadless que admita re-decrypt/re-module, extraer EBOOT.BIN de la propia ISO y ejecutar:

```sh
PPSSPPHeadless --re-decrypt EBOOT.BIN --re-decrypt-out EBOOT.decrypted.elf
PPSSPPHeadless --re-module EBOOT.decrypted.elf --re-out re-out
python tools/audit_game_script.py /ruta/ISO_JP.iso --elf EBOOT.decrypted.elf --re-dir re-out -o local_game_script_v2
```

El máster privado contiene JP, ES vacío, hablante, índice de página, rama, banderas, offset y longitud; vistas Markdown por grupo; el listado completo SCRIPT_COMMANDS.tsv y los textos auxiliares/EBOOT separados. Con --metadata-only se omiten textos originales. La extracción no modifica la ISO ni genera un parche. No publicar el corpus privado. Ver AUDIT_V2.json para detalles verificables.

## Pendientes de una certificación integral
No se ha reproducido cada ruta en PPSSPP (solo arranque comprobado), ni traducido o reinsertado el texto. La cronología se deduce de IDs/flags; algunos hablantes son dinámicos. No se ha descifrado el contenedor cifrado DATA2.DAT ni aplicado OCR/manual a imágenes y vídeos. Las cadenas candidatas del ejecutable/NAME necesitan revisión semántica. No se afirma cobertura total de texto de *toda* la ISO.
