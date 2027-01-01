# Phantom Kingdom Portable — A03 acumulativa experimental

Actualización del 31/12/2026, sobre la ISO japonesa original (SHA-256 `c4bcdb7eb0c25a268b5cacc37e716d06d606a2db62bb00385af7d3bb01d23734`).

## Corrección de fuente

- F649–F64F: Á É Í Ó Ú Ñ Ü. Se añade espacio físico para la tilde/diéresis, desplazando dos filas el cuerpo del glifo en el atlas de 14×16. Las tres rutas de dibujo compensan el desplazamiento en Y, conservando tamaño y línea base.
- F650–F651: ¡ ¿. Rotación de 180° del signo original, no un reflejo vertical. Mismos códigos de alias; no es necesario modificar el máster lingüístico.
- Fuente nativa de 4 bpp y 2.469 bitmaps originales idénticos. 1.411 pares ópticos en tabla de kerning adaptada de FontB A09AZ. Espacio de 3 px. Escritura por caracteres completos de A02 conservada.
- Prueba real en PPSSPP 2.0.2: diálogo diagnóstico idéntico en A02/A03, incluyendo la frase reportada y pares de letras normales/acentuadas; no es la escena original de la captura sino un diálogo de prueba en la misma ruta de dibujo.
- 5.081 filas narrativas; 564 cadenas del ejecutable y 975 campos estructurados de A02 conservados. Presupuesto de 54 bytes / 326 píxeles y controles narrativos validados mediante reparseo. No se garantiza todavía QA visual de todos los cuadros, menús gráficos o rutas.

## FPS

La variante 60 FPS de A02 queda retirada como solución: el cambio del limitador afecta al bucle completo de actualización y renderizado, por tanto acelera el juego. A03 conserva las cuatro palabras originales del limitador de la ISO JP y la cadencia original del gameplay (30 fps).

La llamada del scheduler 088075a0 (desde 088042e8) procesa callbacks de entidades. Se ensayó aisladamente activarla en frames alternos manteniendo la cadencia de presentación a 60; la prueba de interacción con el título no siguió la ruta normal y no certificó 60 imágenes de juego distintas. Variante descartada, no distribuida. Para 60 FPS reales se requiere separar actualización temporal, entrada y renderizado, y verificar escenas, animaciones, combate y velocidad de temporizadores.

## Instalación

Aplicar A03 sobre ISO japonesa original, no sobre ISO ya parcheada. Iniciar PPSSPP desde cero y cargar partida normal, no savestate anterior al cambio. No activar velocidad alternativa. Comparar con las capturas de la propia prueba (en el paquete privado).

## Reproducibilidad

Las herramientas de esta revisión reemplazan las equivalentes de A02 en el directorio de trabajo local; requieren los recursos extraídos de la ISO propia, máster V4 y referencia de métrica A09AZ. El repositorio no incluye ISO, recursos binarios del juego ni banco bilingüe. El informe QA contiene hashes y cobertura.

Orden: `python elf_hook.py` (regenera fuente y tabla), `python menus.py`, `python build_a03.py`, `python validate_a03.py`, `python qa_font_a03.py`. `fps_scheduler_experiment.py` solo para investigación, no integrar.
