# Phantom Kingdom Portable — proyecto de localización al español

Máster de trabajo para la edición japonesa de PSP. La extracción se ejecuta sobre la ISO aportada por el usuario; el repositorio público contiene código y metadatos, no el texto original, ISO ni datos binarios del juego.

## Versión vigente: A16 acumulativa experimental (01/01/2027)

**[QA A16](a16/QA_RUNTIME_A16.md)** · [Manifiesto](a16/QA_PATCH_A16.json) · [Auditoría gráfica](a16/GRAPHICS_A16.json) · [Secundarios](a16/SECONDARY_A16.json) · [Galería 72/72](a16/GALLERY_A16.json) · [Generadores](a16/).

- 215 rótulos revisados, 208 editados; 213 con márgenes de tinta medidos y diferencia máxima de 1 px. Seis carteles grandes con altura de relleno de 30 px y línea base idéntica; tipografía, tracking y proporción uniforme por familia. Rótulos pequeños con variante estrecha sólo donde la UV la necesita.
- 204 ranuras de atlas rehechas a 10× y reducidas a la paleta nativa; cuatro rótulos adicionales de galería corregidos, incluidos Ilustrador y Avance sin clonar fondos. Partes ajenas a las ranuras preservadas.
- Arranque limpio en PPSSPP, tutorial y victoria de diagnóstico, 72/72 ilustraciones recorridas mediante desbloqueo de diagnóstico, idénticas en área central a A11. Sin modificación del ejecutable ni de los diálogos A15, velocidad original.
- Se mantiene la condición experimental: pendientes las apariciones de rótulos en todos los finales y animaciones, guardado/recarga normal de nombres acentuados, otros usos numéricos y créditos. Xdelta privado acumulativo, verificado byte por byte sobre ISO japonesa NPJH50451.

## A15 acumulativa experimental (referencia histórica, 01/01/2027)

**[QA A15](a15/QA_RUNTIME_A15.md)** · [Manifiesto](a15/QA_PATCH_A15.json) · [Distribución](a15/DISTRIBUTION_STATS_A15.json) · [Generadores](a15/).

- Distribución íntegra de 5.081 filas y recuperación de 19 condensaciones técnicas; 54 bytes seguros para historia, 62 para NPC y 31 para opciones de ciudad, con límites de tres líneas y 326 px. 17 nuevas continuaciones de historia generadas/controladas y 3 de NPC; 16 filas exclusivamente en blanco eliminadas por exceder el cuadro. `???` intacto.
- START.KS4 reubicado para no limitar la traducción por el tamaño del contenedor. Xdelta acumulativo, reconstrucción íntegra sobre ISO JP. SCRIPT.DAT y EBOOT conservados byte a byte.
- Arranque limpio de 265 segundos y 18 capturas equivalentes a A14. Los tres diálogos NPC de dos páginas aún requieren comprobación visual en la ruta real. El resto de pendientes de A14 se conserva.

## A14 acumulativa experimental (referencia histórica, 01/01/2027)

**[QA A14](a14/QA_RUNTIME_A14.md)** · [Manifiesto](a14/QA_PATCH_A14.json) · [Auditoría terminológica](a14/TERMINOLOGY_STATS_A14.json) · [Auditoría gráfica](a14/GRAPHICS_A14.json) · [Generadores](a14/).

- 173 cambios efectivos de nomenclatura y redacción; 25 títulos unificados entre catálogo y menú, 6 variantes compactas documentadas. Reconstrucción de las cuatro tablas de diálogo: 5081 entradas, 2634 grupos, 593 menciones contrastadas de nombres principales; signos emparejados por página, `???` conservado.
- 197 ranuras gráficas medidas directamente en los recursos finales, 15 cambiadas; diferencia entre márgenes Y de tinta <=1 píxel dentro de las ranuras auditadas. CHECK/REVISAR, LIFT/LEVANTAR y TEC, entre otros. No se alteran las paletas nativas.
- Arranque limpio A14, MOVER, ATACAR, ¡REVISAR!, técnicas, ENTRADA y resultado de victoria: «Bono 11782». Daño total 33229 en decimal sin 万, en ataque normal de tutorial. Prueba de victoria acelerada mediante diagnóstico; no se afirma partida completa.
- Pendientes: finales con condiciones originales, guardado y recarga normal de nombre acentuado, daños individuales superiores a 9999, créditos y todas las apariciones de rótulos. Parche privado acumulativo sobre ISO JP NPJH50451, velocidad original.

## A13 acumulativa experimental (referencia histórica, 01/01/2027)

**[QA A13](a13/QA_RUNTIME_A13.md)** · [Manifiesto](a13/QA_PATCH_A13.json) · [Generadores y auditoría](a13/).

- Puntuación comprobada en 5081 líneas y 2634 cuadros del máster; 15 correcciones contextuales, 2 cadenas del ejecutable y 2 rótulos de exclamación. Marcador ??? conservado.
- 196 rótulos auditados, 57 desplazamientos finales y 17 regeneraciones. En PPSSPP: ¡REVISAR! 2/2 px de margen y ATACAR 3/2 px; prueba real.
- Prioridad del disco para las 15 entradas traducibles presentes en DATA2; aviso de Petta en español con instalación activada. PV hasta 99 999 999 comprobados en diagnóstico.
- Pendientes: finales con condiciones originales, guardado/recarga de nombres acentuados, otros usos de 万 y comprobación en ejecución de todos los rótulos. Parche privado acumulativo sobre ISO JP NPJH50451, velocidad original.

## A12 acumulativa experimental (referencia histórica, 01/01/2027)

**[QA A12](a12/QA_RUNTIME_A12.md)** · [Manifiesto](a12/QA_PATCH_A12.json) · [Generadores](a12/).

- Seis rótulos de combate unificados y centrados en sus celdas; tres rutas de resultado centradas en Y. Victoria probada en PPSSPP.
- Inspección de 96 fondos MPB, 12 localizados; aviso de Petta comprobado en arranque limpio. Teclado latino 6×15 con acentos, Ñ, Ü, signos de apertura, paso X fijo y cursor correspondiente. Prueba de escritura ÑÉ mediante diagnóstico.
- Galería 72/72 recorrida mediante desbloqueo de diagnóstico; finales y representación general de 万 aún pendientes de certificación. Datos opcionales de instalación deben desactivarse para evitar que los fondos japoneses cacheados sustituyan las traducciones.
- Parche acumulativo desde ISO original JP NPJH50451, entregado en privado; 30 FPS originales.

## A11 acumulativa experimental (referencia histórica, 01/01/2027)

**[QA A10](game_script/v11/QA_PATCH_A10.json)** · **[QA A11](game_script/v11/QA_PATCH_A11.json)** · [Pruebas en PPSSPP](game_script/v11/QA_RUNTIME_A11.md) · [Generadores](tools/a10/).

- A10: 77 ranuras gráficas de 38 imágenes de narración regeneradas con altura, línea base y escala fijas por familia; revisión contextual de introducciones y composición sin parches rectangulares en galería. Conserva CLUT, capacidad y tiempos de animación.
- A11: cuatro cadenas in situ de metadatos de guardado, verificado guardado normal y carga en arranque limpio. La ficha de guardados antiguos se actualiza al volver a guardar.
- Parche acumulativo desde ISO JP NPJH50451, entregado en privado. Velocidad original; sin afirmar cobertura visual de todos los finales ni de todas las ilustraciones desbloqueadas.

## A09 acumulativa experimental (referencia histórica, 01/01/2027)

**[QA A09](game_script/v10/QA_PATCH_A09.json)** · [Prueba real](game_script/v10/QA_RUNTIME_A09.md) · [Generador](tools/a07/build_a09.py).

- Galería: sustituidas las 72 miniaturas con el rótulo inglés por «Bloqueado», conservando número y CLUT. Se recorrieron las seis páginas con 2 de 72 ilustraciones desbloqueadas.
- Guardado y carga real comprobados después del primer combate y de la creación de personajes. No es una partida de capítulos finales.
- Xdelta acumulativo íntegro, velocidad original, entregado en privado.

## A08 acumulativa experimental (referencia histórica, 01/01/2027)

**[Notas A08](game_script/v10/README.md)** · [QA A08](game_script/v10/QA_PATCH_A08.json) · [QA A07](game_script/v10/QA_PATCH_A07.json) · [Herramientas](tools/a07/).

- Se resolvieron los rótulos flotantes del tutorial y el formato de las 120 texturas pendientes; 77 copias de 38 composiciones gráficas narrativas y cuatro copias de los carteles de Inframundos.
- Se mantiene la auditoría completa de DATA2.DAT y la velocidad original; xdelta acumulativo verificado. Prueba real de introducción, tutorial y avance al poblado. La validación avanzada de galería/guardado sigue pendiente.

## A06 acumulativa experimental (referencia histórica, 01/01/2027)

**[Notas A06](game_script/v9/README.md)** · [QA](game_script/v9/QA_PATCH_A06.json) · [Inspección DATA2.DAT](game_script/v9/DATA2_AUDIT_A06.json) · [Herramientas](tools/a06/).

- 68 rótulos editados/revisados en la segunda fase gráfica; máster 10×, reducción a resolución e índices nativos, sin IA. Galería, guardado, carga y cuatro atlas de animación; copia de atlas en ANM0704.DAT y terminología Confinar.
- Inspección exhaustiva de DATA2.DAT: 3.630 entradas, 3.309 idénticas y 321 idénticas tras descompresión, cero recursos exclusivos. Prioridad de lectura corregida para tres recursos traducidos de la caché; los restantes conservados.
- Menú de técnicas: prefijo Arma: comprobado en PPSSPP 2.0.2 con y sin instalación. Todavía se observan carteles flotantes ATTACK y CHECK!, y 120 texturas de animación necesitan validación adicional. Galería y guardado comprobados físicamente en los atlas, no en todas las rutas de juego.
- Xdelta acumulativo comprobado contra la ISO japonesa original, entregado en privado junto a los másteres, informes y capturas. FPS nativos conservados.

## A05 acumulativa experimental (referencia histórica, 01/01/2027)

**[Notas A05](game_script/v8/README.md)** · [Informe QA](game_script/v8/QA_PATCH_A05.json) · [Herramientas](tools/a05/).

- Primera fase gráfica: 132 rótulos en 9 atlas IMY, máster 10×, reducción a resolución y CLUT originales 4/8 bpp, sin IA. 24 de 33 recursos de START2 intactos; el contenedor y sus 12 segmentos conservan sus tamaños.
- Prueba PPSSPP 2.0.2 Linux durante 265 segundos emulados: PV, PE, ATQ, Coste PE y DAÑO TOTAL. ATTACK, 武器, galería, guardado y otros atlas pendientes.
- Xdelta acumulativo verificado sobre la ISO japonesa original; distribución privada junto a los másteres HQ y atlas nativos. Conserva íntegros el ejecutable, la tipografía y los textos de A04.

## A04 acumulativa experimental (referencia histórica, 01/01/2027)

**[Notas de A04](game_script/v7/README.md)** · [Informe QA](game_script/v7/QA_PATCH_A04.json) · [Auditoría residual](game_script/v7/AUDIT_RESIDUAL_A04.json) · [Herramientas A04](tools/a04/).

- 3.651 campos nuevos: 431 técnicas y sus descripciones, 748 objetos y sus descripciones, 294 ubicaciones, 65 eventos y 934 nombres. Todas las estructuras de catálogos reparseadas, 934 offsets validados y datos no textuales conservados.
- 789 índices de cadenas del ejecutable y 85 ubicaciones mixtas auditadas; algunas se solapan con sufijos anteriores. Búsqueda CP932 residual: solo tablas kana y una coincidencia binaria (no demuestra cobertura absoluta).
- Prueba PPSSPP 2.0.2 Linux con partida nueva: menú de técnicas, ejecución de Zodiaco y menú de turno. Etiquetas de HUD pendientes de QA gráfica. A03 y los FPS nativos conservados.
- Parche y máster JP/ES privado; aplicar directamente sobre la ISO japonesa original. La caché cifrada DATA2.DAT y todas las rutas no visitadas quedan por verificar.

## A03 acumulativa experimental (referencia histórica, 31/12/2026)

**[Notas de A03](game_script/v6/README.md)** · [Informe QA](game_script/v6/QA_PATCH_A03.json) · [Herramientas A03](tools/a03/).

- Corrección global de Á É Í Ó Ú Ñ Ü ¡ ¿: acentos separados, cuerpo de letra nativo sin reducción, compensación de Y en tres renderizadores, signos girados 180°. Fuente 4 bpp; los 2.469 bitmaps originales permanecen intactos.
- Prueba comparativa en PPSSPP 2.0.2 de la frase reportada y el alfabeto español en diálogo diagnóstico.
- Se conservan la escritura por caracteres, 1.411 pares ópticos, las 5.081 filas del máster, 564 cadenas de ejecutable y 975 campos estructurados.
- **Se retira A02 60 FPS:** acelera al doble la lógica del juego. A03 conserva el limitador nativo (30 FPS en gameplay). Se descartó un ensayo de scheduler alterno que no mantuvo la interacción normal; 60 FPS reales siguen como investigación.
- El xdelta acumulativo, comparación gráfica e informe/generadores se entregan en privado. Aplicar solo sobre ISO japonesa original.

## A02 acumulativa experimental (referencia histórica, 31/12/2026)

**[Notas A02](game_script/v5/README.md)** · [QA verificable](game_script/v5/QA_PATCH_A02.json) · [Herramientas A02](tools/a02/).

- Escritura progresiva por caracteres completos, no por parejas de bytes. 2.731 fronteras de riesgo detectadas en 1.808 líneas del banco A02; se conservan las cuatro tablas narrativas de V4.
- Dibujo general y proporcional con medición proporcional coherente, espacio de 3 px, mapeo de latín de ancho completo y kerning adaptado de FontB A09AZ. Paginación de tres líneas con presupuesto de 54 bytes y 326 px.
- 564 cadenas de ejecutable y 975 campos estructurados traducidos (CHAR, WISH y PROTECTION). Pendientes HUD gráfico, catálogos adicionales y vídeos.
- Variante de prueba 60 FPS **retirada**: el número de fotogramas aumentó, pero se aceleró la ejecución completa del juego. A02 normal conserva la cadencia original.
- Pruebas reales en PPSSPP 2.0.2 Linux: título, encuentro de Raiden y tutorial de combate. No representa QA de todas las rutas.

Los archivos históricos están archivados; utilizar A15 para la prueba actual.

## GAME SCRIPT ES V4 / A01 (referencia histórica, 31/12/2026)

**[V4 — Auditoría contextual y primer xdelta](game_script/v4/README.md)**. 5.081 filas originales cubiertas (4.991 traducidas y 90 de maquetación), revisión de 854 indicadores contextuales, 547 registros antes pendientes, 161 cambios lingüísticos y 15 condensaciones técnicas. Glosario de 62 términos y 39 perfiles de voz.

- [Auditoría contextual V4](game_script/v4/AUDIT_CONTEXT_V4.json).
- [QA del parche A01](game_script/v4/QA_PATCH_A01.json): reparseo de cuatro tablas, controles conservados, 54 bytes de texto por línea y ancho visible medido, 15 páginas de continuación y 6 instrucciones de texto SCRIPT adicionales.
- [Glosario V4](game_script/v4/GLOSSARY_V4.tsv) y [perfiles de voz](game_script/v4/SPEAKER_VOICES_V4.tsv).
- [Herramientas de reinserción A01](tools/a01/): fuente nativa 4 bpp, métrica proporcional, kerning de 1.399 pares adaptado de FontB A09AZ, espacio de 3 px.
- Prueba PPSSPP 2.0.2 Linux: escena inicial, selección del tutorial y primer ataque en combate. Pendientes otras rutas y dispositivos, menús, gráficos y subtítulos de vídeo.

El xdelta y el máster bilingüe se entregan en privado. La ISO original y los recursos binarios no se incluyen en el repositorio público.

## GAME SCRIPT ES V3 (referencia histórica, 31/12/2026)

**[V3 — Traducción contextual, voces y auditoría](game_script/v3/README.md)**: 4.991 segmentos textuales traducidos del japonés, 90 de maquetación conservados, 5.081 IDs y 582 escenas. 39 perfiles de voz, 16 invitados identificados por clase del ejecutable y 176 casos de contextualización documentados. Consulte el [informe V3](game_script/v3/AUDIT_V3.json), [perfiles de voz](game_script/v3/SPEAKER_VOICES.tsv), [glosario](game_script/v3/GLOSSARY.tsv) y [casos contextuales](game_script/v3/CONTEXT_RANGES.tsv). El máster bilingüe completo se conserva en el paquete privado V3; este repositorio contiene código y metadatos. Traducción en borrador, pendiente de QA visual y reinserción.

## Auditoría V2 (31/12/2026) — referencia

**[Auditoría y GAME SCRIPT V2](game_script/v2/README.md)** — 5.080 segmentos, 5.008 registros; 125.993 instrucciones SCRIPT delimitadas, incluidas 9.342 condiciones. Se conservaron todos los IDs V1 y se añadieron seis segmentos. El índice de V2 separa la historia principal, Petta, eventos opcionales, finales, NPC, ciudad y ayuda/tutoría, con variantes, retratos, flags y referencias.

- [Informe de cobertura](game_script/v2/AUDIT_V2.json)
- [Bifurcación de finales](game_script/v2/ENDING_ROUTES.tsv)
- [Hablantes y evidencia](game_script/v2/SPEAKER_INDEX.tsv)
- [Inventario de recursos](game_script/v2/RESOURCE_INVENTORY.tsv)
- [Extractor/auditor de V2](tools/audit_game_script.py)

El máster original JP/ES se genera **en privado** desde la ISO aportada. La cronología y los hablantes dinámicos requieren verificación de las rutas en PPSSPP. No se ha certificado el texto de DATA2.DAT, imágenes o vídeos. Consulta las instrucciones V2 para reproducir esta auditoría.

---

## V1 (referencia histórica, sustituida por V2)

## Generar GAME SCRIPT
Requiere Python 3.10 o posterior (solo biblioteca estándar). Si la copia propia está dividida en archivos ZIP, unir las partes en orden y extraer la ISO previamente.

```sh
python tools/extract_game_script.py "/ruta/a/Phantom_Kingdom_Portable_JPN.iso" -o local_game_script
```

Se genera:
- `GAME_SCRIPT_MASTER.tsv`: máster bilingüe, texto japonés, columna ES vacía, estado, escena, identificador, offset, paginación candidata, códigos y observaciones.
- `TALK.tsv`, `PEOPLETALK.tsv`, `TOWNTALK.tsv`, `SCRIPT.tsv`: corpus dividido por tabla.
- Los cuatro archivos .md: vista legible por escena, en el orden del índice original.
- `RECORDS_RAW.jsonl`: respaldo local para conservar encabezados y códigos sin reinterpretar.
- `EVENT_INDEX.tsv`: índice de eventos; `RECORD_INDEX.tsv`: todos los registros, incluso los que no tienen texto.
- `AUDIT.json`: cobertura, huellas SHA-256 y limitaciones técnicas.

El TSV es la fuente primaria para traducir. No alterar los campos ID, source, offset o byte_length; rellenar ES y marcar status. Los Markdown son vistas auxiliares, no archivos de reinserción. Conservar la fuente japonesa y bytes originales de forma local.

## Inventario verificado
| Tabla | Registros | Segmentos |
|---|---:|---:|
| TALK.DAT | 1.207 | 4.135 |
| PEOPLETALK.DAT | 339 | 781 |
| TOWNTALK.DAT | 57 | 104 |
| SCRIPT.DAT | 3.405 | 54 |
| Total | 5.008 | 5.074 |

De los 5.074 segmentos, 88 son exclusivamente espacios de maquetación. El índice EVENT.DAT tiene 65 registros auxiliares. La búsqueda independiente de secuencias largas de pares CP932 no dejó coincidencias sin catalogar en las cuatro tablas. Eso no demuestra cobertura del 100% de todo el juego.

## Estructura pública
- `game_script/GAME_SCRIPT_INDEX.tsv`: índice editable de segmentos (sin JP); conserva ES, nombre de personaje, capítulo y notas para completar.
- `game_script/RECORD_INDEX.tsv`: índice de registros y huellas.
- `game_script/EVENT_INDEX.tsv`: índice de eventos numéricos.
- `game_script/AUDIT.json`: inventario y comprobaciones.
- `tools/extract_game_script.py`: extractor reproducible.

Regenerar solo metadatos, sin texto ni bytes del juego:

```sh
python tools/extract_game_script.py "/ruta/a/ISO_JP.iso" -o game_script --metadata-only
```

**Limitaciones:** capítulos narrativos y nombres de hablantes requieren cotejo manual con eventos y runtime. El código de hablante, voz, página y línea es candidato, no semántica confirmada. SCRIPT.DAT usa dos formatos verificados de cadenas, pero su bytecode restante no ha sido desensamblado. DATA2.DAT (PGD) y textos residentes en ejecutables están fuera de esta extracción. No se ha implementado reinserción ni probado visualmente en PPSSPP.
