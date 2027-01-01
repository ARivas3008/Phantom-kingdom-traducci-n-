# A12 — Auditoría visual y correcciones acumulativas (2027-01-01)

Base A11, juego japonés NPJH50451. Velocidad original 30 FPS. No se empleó generación de imágenes por IA: edición tipográfica a alta resolución y reducción a los índices y paletas nativas, con preservación del fondo, bordes y formatos.

## Cambios y evidencia
- MES_MJ: seis rótulos de combate, una sola familia tipográfica, altura de mayúsculas de 30 px nativos, escala horizontal común, centrados verticalmente en sus celdas de 42 px; CLUT y formato 4 bpp conservados. Tres rutas de resultado reajustadas en Y (+70/+70/+54 unidades nativas) para centrar rótulo y panel de recompensa. Captura de victoria real en PPSSPP desde inicio limpio (HP del enemigo puesto a cero por depuración para alcanzar el resultado); esta prueba usa los mismos bytes MES_MJ y EBOOT que la versión final. No se verificaron los seis rótulos en todas sus apariciones durante partidas normales.
- 96 BG*.MPB inspeccionados mediante decodificación; 12 corregidos: BG020, BG030–035, BG172, BG173–176. Incluye avance, imágenes narrativas, advertencia del modo «Papá, rey supremo» y cuatro títulos. BG172 confirmado mediante arranque limpio de A12 final. Los restantes se verificaron en el recurso nativo decodificado, no todos en ejecución.
- Teclado: dos tablas latinas, seis filas de quince teclas, paso X fijo de 30 unidades y cursor alineado con la celda; paso Y original, vista previa de nombre alineada, página latina inicial en las dos rutas de alta. Ñ, vocales acentuadas, Ü, ¿, ¡ en la misma tabla; se sustituyeron algunos símbolos antiguos para hacer sitio. Páginas japonesas subsisten. Prueba aislada en PPSSPP con estado previo A07 y código/tablas de A12 inyectados y comprobados en RAM: selecciones Ñ y É confirmadas por códigos F6 4E F6 4A. Falta confirmación del guardado y recarga del personaje en partida normal desde A12.
- Galería: 72/72 ilustraciones recorridas y capturadas en A11 mediante desbloqueo de diagnóstico en RAM; recursos de galería idénticos en A12. No certifica los requisitos de desbloqueo en partida normal.
- Unidad 万: cantidades urbanas 9999, 10000, 12345, 99999, 100000 y 99999999 comprobadas en A11 por inyección de valores RAM; se muestran como números decimales. El bono en la victoria A12 también se muestra decimal. El glifo original permanece en atlas; faltan usos de 万 en otros contextos, especialmente daño/HP. No se declara resuelto globalmente.
- Finales: nueve intentos de redirigir el guion a 80701, 80801, 90701, 90801, 90899, 90901, 91101, 91201, 340599 por depuración. No todos arrancan correctamente sin sus flags de contexto; 90899 muestra créditos. Persisten roles en inglés en créditos. No equivale a verificar todos los finales mediante sus condiciones originales.
- DATA2.DAT: auditoría A06 de 3630 entradas (3309 idénticas y 321 idénticas tras descompresión). Los 12 fondos A12 están también en el archivo de instalación original. El filtro de caché heredado sólo cubre START.KS4 y CGMODE1/2_01.IMY, no estos fondos. Probar sin datos opcionales de instalación del juego; no borrar partidas. El uso de la caché original puede mostrar recursos japoneses.
- Parche acumulativo reconstruido y comprobado byte a byte. Aplicar a ISO japonesa original, no a A11.

## Huellas SHA-256
ISO base c4bcdb7eb0c25a268b5cacc37e716d06d606a2db62bb00385af7d3bb01d23734
xdelta 57cc15e99c17b08f7bd59355a85b4346bc4ecfc038577a17877cabf44a693782
ISO A12 771bdec072e51c0a511daf71cee09b2ff3d9cc0e9e9c1ebd9e2e27b5f8b2dbe1

Estado: experimental; no se cierra auditoría visual integral.
