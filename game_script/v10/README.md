# A08 acumulativa — 01/01/2027

## A07–A08

- 329 texturas de animación decodificadas y auditadas (209 comandos de 16 bits, 120 de 32); corrección del atlas flotante localizado por huella GPU: ATACAR y ¡REVISAR! observados en el tutorial.
- 77 copias de 38 composiciones narrativas distribuidas en 42 archivos (introducción, ubicaciones, presentaciones, transiciones, finales y créditos); edición tipográfica 10×, reducción a índices nativos, sin IA.
- A08: 7 rótulos de Inframundos en 4 copias del atlas, 28 UV adaptadas; 4bpp y CLUT original. Comprobación binaria completa; no todas las rutas de estos rótulos se han observado en juego.
- DATA2.DAT: 3.630 entradas; 3.309 idénticas byte a byte y 321 idénticas después de descomprimir; cero entradas exclusivas. Se conserva el redireccionamiento A06.
- PPSSPP 2.0.2: introducción, tutorial, selector de acciones y avance al poblado/creación de personajes. Para superar la fase inicial de la prueba se utilizó una modificación temporal de PV de enemigos solo en RAM; no está en el parche. No se certifica la galería ni el guardado avanzado hasta reproducir el flujo completo.
- Se conserva la velocidad original. Se preservan 11 copias de un atlas clasificado como escritura ficticia. La comprobación de todo el xdelta se hizo contra la ISO japonesa original.
- El paquete privado contiene los másteres editables, capturas y traducciones. Este repositorio conserva solo herramientas y metadatos de QA.

Reproducir con los recursos aportados por el usuario y las dependencias de las fases anteriores (extractor, composer VCDIFF, decodificador IMY); ejecutar los scripts según su disposición de carpetas de trabajo. El mapa privado de texto y los recursos nativos generados se requieren para reconstruir el parche.
