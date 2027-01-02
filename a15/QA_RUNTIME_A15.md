# A15 — Distribución íntegra de diálogos (01/01/2027)

Base acumulativa A14, ISO japonesa NPJH50451. No se modifican fuentes, gráficos, velocidad ni catálogos de A14. El objetivo es independiente: conservar la redacción y distribuir íntegramente el contenido.

## Implementación y resultados

- 5.081 filas del máster verificadas exactamente una vez, con agrupación por registro, CONTROLES y opción. 19 filas recuperadas de las condensaciones técnicas documentadas (15 de A01, 4 ajustes A14); se conservan las decisiones de tratamiento y terminología posteriores. No se cambia el resto del máster. Se verifica la igualdad del texto normalizado antes y después de cada distribución, sin partir palabras. Los 2.634 grupos originales mantienen signos equilibrados y `???` literal.
- Historia: 56 bytes físicos por línea, presupuesto seguro de 54 bytes de texto incluyendo relleno; anchura proporcional máxima de 326 px. Continuación mediante opcode 02 cuando se completan tres líneas. 15 continuaciones producidas por el agrupamiento y dos adicionales al controlar el total físico de una página a través de múltiples runs. Se suprimen 16 líneas exclusivamente en blanco que excedían la tercera posición; no se suprime texto. 97 opciones de historia: 40 bytes máximos, 56 físicos.
- Conversaciones NPC: rutina nativa distinta, 64 bytes físicos por línea, 62 bytes seguros con alineación par. Registros 2, 13 y 184 necesitan dos páginas: el opcode 02 espera confirmación y restablece los cursores; no se sustituye FF, que finaliza la interacción. 339 registros, 781 filas; máximo 62 bytes y 326 px de contenido. Reparseo de los registros ejecutables: máximo tres líneas por página. El registro dummy 338 tiene relleno histórico posterior a FF; se conserva sin ejecutarlo.
- Ciudad: misma capacidad de 64 bytes de diálogo; las opciones se copian mediante strcpy en ranuras de 32 bytes. Se retira únicamente su relleno par innecesario (no se cambia la grafía ni el orden de las opciones). 39 opciones, 31 bytes máximos más el NUL, 185 px máximos. Máximo de dos líneas narrativas en la tabla actual.
- SCRIPT.DAT: 59 filas, 65 instrucciones textuales. Se verifica integridad de las palabras y reconstrucción binaria idéntica a A14. No se inyectan opcodes TALK en esta ruta de ejecución distinta.
- Contenedor: START.KS4 excede por 432 bytes la capacidad del hueco anterior (6.474.752 bytes). Se reubica manteniendo YKCMP literal y DSARC; el EBOOT se copia sin modificar su contenido a la nueva última extensión de la ISO. Se actualizan tamaños y extensiones ISO9660, directorio PSPFS y tamaño de volumen. No se abrevia ninguna frase para que el archivo quepa. 24 registros TALK, 178 PEOPLETALK y 16 TOWNTALK cambian respecto de A14.
- Verificación íntegra del VCDIFF contra ISO japonesa original y reconstrucción final, byte a byte. Xdelta acumulativo, no incremental.

## PPSSPP real y límites de la prueba

- Arranque limpio de la **ISO final A15** en PPSSPP 2.0.2 Linux, 265 segundos emulados, tutorial de movimiento y combate. 18 capturas en los puntos temporales A14; todas las capturas comparadas son equivalentes píxel a píxel. No se produjo caída durante el recorrido.
- Se obtuvo conversación con Zetta desde un savestate antiguo de ciudad. Eso verifica navegación diagnóstica, no la carga de las tablas A15 en una partida normal avanzada (los savestates arrastran RAM antigua).
- Se intentó capturar las nuevas continuaciones NPC mediante punto de interrupción nativo; no se alcanzó la ruta de interés en ese savestate. Por tanto, la paginación específica de los tres registros NPC está **comprobada estáticamente**, no certificada visualmente. Las rutas originales de todos los finales, guardado/recarga de nombres acentuados, daños individuales altos y créditos siguen pendientes. No se afirma que todo el juego haya sido recorrido.
- La validación de caracteres y ancho es estática para el corpus completo; ningún resultado puede sustituir el recorrido de todos los contextos reales del renderer.

## Integridad
- source_sha256: c4bcdb7eb0c25a268b5cacc37e716d06d606a2db62bb00385af7d3bb01d23734
- target_sha256: 64a5b0eafea49cfc235c5407cb28790cacb819d217ba391ac9452f191ff746de
- patch_sha256: 1a05aaa5645dc4163086fa64c994406335b4c4224306164d435315a4b0beae18
- patch_bytes: 35591679
- Aplicar directamente sobre la ISO japonesa original; no aplicar encima de A14.
