# A16 — tipografía gráfica y centrado en Y (01/01/2027)

Base A15 completa, ISO japonesa NPJH50451. No se modifica EBOOT ni SCRIPT.DAT, TALK.DAT, PEOPLETALK.DAT o TOWNTALK.DAT; quedan todas las correcciones de paginación, signos, teclado, cache y FPS anteriores. Parche acumulativo para ISO japonesa original, no para A15.

## Control de recursos

- 204 ranuras regeneradas de 13 atlas/segmentos: 73 de ANM0000 (cinco texturas), 6 MES_MJ, 38 NUMBER_2, 36 SYS1, 32 SYS_ICON, 3 SYS3, 2 SYS4, 6 SYS5, 8 ICON.
- 11 rótulos adicionales auditados: galería (8), Cargando... embebido (1), tarjetas de guardado (2). Cuatro corregidos en la galería: Volver en ambas vistas, Avance e Ilustrador. Se conserva la reconstrucción del pergamino original limitada a los píxeles de tinta; no se clona un rectángulo sobre el fondo.
- 215 total; 208 editados. En 213 se midieron explícitamente los márgenes verticales del raster (incluida la tinta de los dos rótulos sobre pergamino); 0 diferencias mayores de 1 px. Las dos tarjetas conservan las mismas métricas de A10 y su fondo original. En celdas con descensores/acento se centra ópticamente la tinta completa manteniendo proporciones de las letras. La comprobación es respecto de la UV, no de todas las animaciones y transformaciones posibles en pantalla.
- Seis carteles mayores MES_MJ: altura de relleno 30 px (y=6 inclusive a 36 exclusive) y contornos visibles y=4..38 exclusive en las seis celdas de 42 px. Una sola fuente Nimbus Roman Bold, tracking uniforme y escala horizontal común. La apertura ¡ se conserva invertida correctamente y comparte métrica con !.
- Rótulos de acción: altura común y tracking por tamaño de celda. La comprobación en PPSSPP de la primera prueba detectó exceso de condensación; edición final usa Nimbus Sans Bold de ancho regular para la familia principal y sólo versiones estrechas para las UV pequeñas/estrechas (por ejemplo LEVANTAR y ENTRAR); no se abrevian las frases para resolver desbordes.
- Render de maestros a 10× y reducción por Lanczos a índice nativo. Dimensiones, bpp, paletas CLUT, offsets de ranuras, pixeles ajenos a las ranuras y recursos de script conservados; round-trip de cada textura comprobado. No generación de imágenes mediante IA.
- 77 ranuras narrativas y 12 fondos de A10/A12 se conservan sin regenerar: sus métricas ya estaban unificadas. El cambio es tipográfico; no se afirma nueva traducción completa de textos residuales.
- El xdelta final se reconstruyó íntegramente, comparando todos sus intervalos con ISO objetivo y fuente; EBOOT y tablas de diálogo sin modificaciones. SHA-256 en QA_PATCH_A16.json.

## Ejecución real

- Arranque limpio PPSSPP Headless con el A16 final durante 265 segundos emulados, 18 capturas. Intro, diálogo, tutorial MOVER, ATACAR, ¡REVISAR!, menú de técnicas, HUD, daño y pantalla de combate sin caída. Véase captura comparativa A15/A16.
- Victoria en A16 final desde ese estado limpio; se aceleró el resultado con HP enemigo a cero sólo en la RAM emulada, sin modificar el parche. FASE SUPERADA y bono decimal visibles, tipografía centrada. No constituye victoria normal de una partida completa.
- Galería: prueba desde arranque de A16 final con copia del guardado de diagnóstico de A11 y desbloqueo de rama en RAM; vistas de cuadrícula y detalle, Avance/Ilustrador, Volver/Sig. Se recorrieron y capturaron 72/72 ilustraciones. 72 áreas centrales de ilustración (x=72..439, y=20..251, a 512×272) distintas y exactamente iguales a sus capturas A11 respectivas; hashes en GALLERY_A16.json. No certifica requisitos de desbloqueo normales.
- La carga del guardado de diagnóstico sirvió a la galería; la creación y recarga normal de nuevos nombres acentuados sigue pendiente.

## Límites

No se declara certificada cada aparición de los rótulos en los finales ni durante todas las animaciones; no se completó una partida normal hasta cada final. Tampoco se reclama validación de todas las unidades numéricas en todos los contextos, de todos los créditos ni de guardado/recarga normal. El motor y sus coordenadas están intactos en esta revisión; eventuales sesgos de colocación dependientes de animación requieren evidencia de pantalla y ajuste específico del motor. A16 continúa siendo experimental.
