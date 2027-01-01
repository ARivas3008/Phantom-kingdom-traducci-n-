# A13 — puntuación, centrado y pruebas acumulativas (01/01/2027)

Versión final revisada de A13, acumulativa sobre A12. Aplicar a ISO japonesa NPJH50451. Sin IA generativa de gráficos, 30 FPS originales.

## Texto
- 5081 registros de texto, 2634 grupos por página y registro, revisión de signos por contexto completo (no por línea suelta).
- 15 entradas corregidas con cotejo JP; 9 registros TALK afectados, resto idéntico a A03. Pram: Reina Demonio; tartamudeo de Salomé, interrogación/exclamación mixta y monólogos. La regeneración usa la fuente y paginador A03, comprueba 54 bytes y 326 px máximos; sin cambios en controles ni variantes de diálogos no afectados.
- Ningún signo de apertura/cierre desequilibrado tras el análisis del máster. **??? permanece literal** como marcador de dato oculto, tanto texto como pictograma. No se convierte en ¿??? ni se elimina.
- Auditoría adicional de 975 campos auxiliares, 3651 campos de catálogo, 564 cadenas de menú, 225 entradas EXE A04, 85 cadenas mixtas, 38 composiciones narrativas y 12 fondos A12. Corregidas 2 cadenas físicas de EBOOT (racha, reencarnación); una pregunta repartida en dos cadenas contiguas conserva ambos signos. SUBE/BAJA reciben apertura de exclamación en atlas SYS1. Esto es auditoría mecánica integral de los índices conocidos y revisión contextual de hallazgos, no certificación de exactitud semántica de cada traducción.

## Centrado
- 196 rótulos auditados en sus coordenadas nativas, 57 desplazamientos efectivos en la revisión final; 17 regeneraciones tipográficas de atlas flotante (misma familia y alturas por ranura). La primera revisión previa contaba 71 desplazamientos, pero la validación óptica real exigió rectificar el desplazamiento de varios rótulos.
- En PPSSPP, arranque limpio, cuadro de tutorial a 188 s: ¡REVISAR! márgenes visibles 2/2 px, ATACAR 3/2 px. Medición del píxel blanco (valor mínimo RGB 145) dentro del interior del marco en los rectángulos (188,32)-(289,49) y (205,96)-(277,110). Capturas reales, no simulaciones. Se mantiene el marco, flecha y CLUT.
- Victoria comprobada con HP de enemigos puesto a cero por depuración, en candidato A13 previo al ajuste óptico; EBOOT y MES_MJ idénticos a A13 final. Se verificó rótulo y recompensa. Los seis rótulos grandes conservan atlas A12. No se verificaron los 196 de manera individual en ejecución.
- Índices de todos los archivos IMY modificados comprobados por decodificación tras reinserción; bytes fuera de rectángulos y metadatos ANM no alterados.

## Datos instalados
- A12 tenía 15 entradas modificadas también en DATA2.DAT (12 BG, START.KS4, CGMODE1/2_01.IMY); nuevo filtro de prioridad UMD para esas 15, huella sobre primeros 16 bytes de nombres NUL-padded sin colisiones en las 3630 entradas. No edita DATA2 ni sus offsets en disco.
- Arranque con instalación QA original: pantalla «Datos instalados en uso»; aviso de Petta en español en A13 (cache_petta24.png). No certifica cada ruta de esos 15 recursos.

## Otros pendientes
- PV de Zetta en técnica: 9999, 10000, 123456 y 99999999 mostrados en decimal, por inyección RAM de diagnóstico. No se modificaron las partidas reales. Complementa la comprobación de moneda A12. El glifo 万 aún existe en los atlas; faltan daños y otros contextos.
- Galería: conservar prueba A12 de 72/72 mediante desbloqueo de diagnóstico. No equivale a desbloqueo normal.
- Teclado: conserva A12. En prueba con copia de guardado antiguo se abre un diálogo de creación pero no se completa el recorrido hasta guardado de un nombre acentuado; el mismo comportamiento se reprodujo en A11 y A12. No se certifica este caso.
- Finales: A12 identificó rutas y se realizaron nueve redirecciones de diagnóstico. No se han completado todas las rutas con flags originales; créditos y posibles textos visuales residuales pendientes. No se declara 100% de QA.

## Integridad
SHA256 parche final: 965d7bfd4c7cb694ef2a170f3e3176475eb88517ecb839ba86a31b98b4622878
SHA256 ISO final: 65821b1638da83ecefe09b9b7975fdcf82781febda1eed2605d1f80745aa7347
SHA256 ISO JP: c4bcdb7eb0c25a268b5cacc37e716d06d606a2db62bb00385af7d3bb01d23734
Verificación VCDIFF byte a byte completa.
