# A14 — Auditoría transversal de nomenclatura y rótulos (01/01/2027)

Base A13 acumulativa. ISO japonesa NPJH50451. Sin generación de imágenes por IA; se conservan paletas originales, 30 FPS y el marcador literal `???`.

## Terminología y texto

- Cuatro tablas de diálogo reconstruidas y comprobadas contra las tablas previas, conservando todos los IDs de registro: TALK, PEOPLETALK, TOWNTALK y SCRIPT. 5081 entradas, 2634 grupos por página/registro; 593 referencias a nueve nombres principales contrastadas en la página completa. Una excepción de equivalencia contextual (el interlocutor habla directamente a Zetta en segunda persona) no requiere introducir el nombre.
- 173 campos realmente modificados: 131 PEOPLETALK, 1 TALK, 1 TOWNTALK, 26 EVENT, 11 EBOOT, 1 MAGIC, 1 MITEM y 1 NAME. Se corrige el calco de los honoríficos en tercera persona (el señor/la señora, al/del señor), con dos frases condensadas para mantener tres líneas. Sin alterar el uso de tratamientos o el registro del hablante. 3651 campos de catálogo indexados. 31 títulos de eventos divergentes en el catálogo y el menú: 25 pasan a una misma forma; 6 conservan una forma extensa y una compacta por capacidad fija y matiz. Se normaliza, entre otros, el título alusivo a «Y no quedó ninguno», el nombre Charis y el término Bono. «Megabono» en técnicas. Se distingue Confinar de Invocar. Nombre completo Alexander sólo cuando corresponde al original, Alex en las menciones abreviadas.
- Capacidad verificada: 54 bytes de contenido por línea, incluidos rellenos de codificación; 326 px máximos en la reconstrucción. No se añadieron páginas sin control, no se desbordan las tres líneas de diálogo NPC, ni las opciones de menú. Puntuación equilibrada por página; `???` continúa sin signos añadidos.
- Se detectó un candidato intermedio con START.KS4 excediendo el alineamiento original; el empaquetado con compresión alternativa falló al arrancar. Descartado: la versión final usa el empaquetador literal probado y mantiene el tamaño de archivo y de bloque de A13. Arranque limpio completo de 265 segundos emulados, incluyendo tutorial de movimiento y ataque. Este informe corresponde únicamente a la versión final.

## Gráficos

- 197 ranuras reales redecodificadas y medidas, 15 con cambios efectivos. Diferencia entre el margen superior e inferior de la tinta de cada ranura: como máximo 1 píxel, según el índice de fondo de cada familia y el rectángulo nativo auditado. No equivale a asegurar la posición óptica de todos los rótulos del juego en pantalla.
- Se conservan CLUT y los índices fuera de las zonas de texto. Edición tipográfica a escala HQ y reducción; las variantes de CHECK se unifican como REVISAR; LIFT se presenta como LEVANTAR donde cabe y ALZAR en el icono estrecho de 29 px. ENTRAR en el rótulo de acción de mayor tamaño; ENTRA en la variante compacta. TEC sin tilde para la estadística, Téc./Técn. para técnica. Exclamación gráfica japonesa de sorpresa adaptada como «¡Mentira!» en lugar de la frase truncada anterior. No se inventa una traducción del marcador `???`.
- Capturas finales reales archivadas: MOVER (156 s), ¡REVISAR!/ATACAR (188 s), técnicas (196 s), ataque en área (204 s), ENTRADA (218 s), DAÑO TOTAL (220 y 227 s). En la pantalla de resultado se muestra «Bono 11782» en lugar de «Bonus 11782»; victoria obtenida mediante preparación de HP de enemigos en RAM de diagnóstico, no jugando todos los combates normalmente. Las dimensiones del rótulo FASE SUPERADA permanecen iguales a A13.
- Prueba adicional de daño normal en el tutorial, ataque Zodiaco: DAÑO TOTAL 33229, mostrado en decimal sin 万. No se alteraron las estadísticas para esa prueba. Este cubre el total de daño por encima de diez mil; no demuestra todavía daño individual >=10000 ni todos los formatos numéricos.

## QA pendientes

- No se han recorrido las condiciones originales de todos los finales ni todos los créditos; aún faltan sus posibles textos visuales residuales. No se declara el final de la auditoría integral.
- No se comprobó guardado y recarga normal de un nombre con Ñ y vocales acentuadas en A14. Intento de llegar a ciudad desde resultado diagnóstico reingresó al tutorial; no se usa como prueba de guardado.
- Galería conserva el recorrido de 72/72 mediante desbloqueo diagnóstico de A12, no todos los desbloqueos naturales. A14 no cambia esos recursos.
- Pendiente observar todas las ranuras en sus rutas reales de ejecución, no sólo en el atlas; validar daños individuales >=10000, contextos numéricos restantes y el resto de textos de créditos. DATA2 mantiene el filtro de prioridad A13; no se ha efectuado recorrido de todos los recursos cacheados nuevamente.
- Estado experimental, no final de traducción. No se han certificado todos los significados de las 5081 entradas mediante revisión humana línea por línea.

## Integridad

- ISO JP SHA256: c4bcdb7eb0c25a268b5cacc37e716d06d606a2db62bb00385af7d3bb01d23734
- ISO A14 SHA256: 3621afaf7e3383eb87318a866e5db8595aa2349b93e5f8c37da2e2d35aabd6e3
- Xdelta A14 SHA256: 2145356f0c1a1726a3670e95a88856aa5853be419c63a102b60a3ba91d8bd162
- Reconstrucción VCDIFF íntegra comparada con ISO final byte a byte. Aplicar el xdelta sobre la ISO japonesa original, nunca sobre A13.
