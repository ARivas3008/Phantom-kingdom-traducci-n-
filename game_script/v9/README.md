# Phantom Kingdom Portable — A06 experimental acumulativa
## 1 enero de 2027
Base: A05, ISO japonesa NPJH50451 exclusivamente. Aplicar el xdelta acumulativo a la ISO original, no sobre A05.
## Recursos gráficos
- 68 zonas de texto editadas o revisadas. Máster de rotulación 10×, rasterizado a dimensiones nativas y a los índices de las paletas del original. Sin generación de imágenes por IA.
- Cuatro atlas de ANM0000.DAT, incluida una copia exacta del atlas 19f00 en ANM0704.DAT; galería CGMODE1/2, imágenes NODATA/SAVE, carga embebida en EBOOT y terminología Confinar en NUMBER_2.
- Traducciones como Atacar, Defensa, Confinar, Invocar, Mover, Magia, Lanzar, Nivel+, avisos de combate, Ilustrador, Elegir, Aceptar, Página, Volver, Datos nuevos, Datos guardados y Cargando. Los originales de galería, PNG y las paletas de animación se conservaron fuera de las zonas editadas.
- En la pantalla de técnicas, el prefijo japonés de arma era construido directamente por tres instrucciones MIPS. Se sustituyó por Arma: sin alterar el tamaño del búfer.
- Los atlas de animación usan CLUT externas. Las previsualizaciones de esos atlas son mapas de índices en gris, no colores finales de PPSSPP.
## DATA2.DAT: auditoría completa del contenedor
- 219.652.832 bytes cifrados; 216.273.408 bytes del contenedor nativo PSPFS_V1 leídos por la rutina de instalación del juego en una prueba local.
- 3.630 entradas comprobadas contra las 3.808 de DATA.DAT: 3.309 idénticas en bruto; 321 MPD con representación comprimida diferente y contenido descomprimido idéntico. Cero entradas exclusivas y cero cargas semánticamente distintas.
- La caché original podía prevalecer sobre START.KS4 traducido. El ejecutable ahora excluye exactamente START.KS4, CGMODE1_01.IMY y CGMODE2_01.IMY del índice de caché en RAM. Los demás 3.627 recursos permanecen disponibles. ANM0704.DAT no existe en esa caché.
- DATA2.DAT, la instalación y sus offsets permanecen intactos. El informe y el índice no contienen claves ni un dump del juego.
## Validación
- Xdelta completo decodificado y comparado byte por byte con la ISO objetivo; hashes en QA_PATCH_A06.json.
- Relectura de los archivos reinsertados, igualdad de paletas, matrices de índices y límites de los huecos nativos. Los otros integrantes del START.KS4 se conservan.
- PPSSPP 2.0.2 Linux, partida iniciada desde cero con y sin datos instalados; capturas del tutorial y menú de técnicas. FPS nativos, sin aceleración.
- El índice DATA2 cubre todos sus recursos, **no equivale** a cobertura visual completa de todas las rutas. Galería y pantallas de guardado comprobadas por análisis de gráficos, no mediante una partida avanzada. En ANM0000 se decodificaron 209 de 329 texturas IMY; 120 requieren validación adicional del formato. El sistema de PSP puede mostrar labels propios del idioma del emulador.
- En ambas pruebas persisten los carteles flotantes ATTACK y CHECK!, pese a corregirse dos variantes del atlas y una copia exacta. El origen adicional de dibujo queda pendiente; por ello no se declara la fase gráfica finalizada al 100%.
## Reproducción
Los scripts esperan la estructura local de fases previas: work/v8 con A05, work/game_script_v2/tools con el lector ISO/PSPFS/DSARC/YKCMP, work/fontkit con compose/vcdiff, work/start.dec con START.KS4 original descomprimido y work/v7/EBOOT_A04.elf. secondary_graphics.py, anm_graphics.py y fix_terminology.py preparan los cambios desde los activos locales; build_a06.py genera el xdelta. audit_data2.py compara un volcado local autorizado ya obtenido contra el disco. No se distribuyen las ISO, DATA2 descifrado ni ejecutables originales.
