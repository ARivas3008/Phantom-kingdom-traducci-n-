# A04 — localización textual ampliada (01/01/2027)
Parche acumulativo para la ISO japonesa original. No aplicar sobre A03.
 
- A03 permanece intacta en las siete tablas ya traducidas, tipografía proporcional y limitador nativo.
- A04 integra 3.651 campos de los catálogos MAGIC, MITEM, DUNGEON, EVENT y NAME: 431 técnicas y sus descripciones, 748 objetos y sus descripciones, 294 ubicaciones, 65 títulos y 934 nombres aleatorios. Los 934 offsets del banco NAME se reconstruyeron y verificaron por grupo.
- 975 campos estructurados de A03 se conservan. 789 índices del inventario inicial del ejecutable y 85 ubicaciones de cadenas mixtas auditadas (algunas solapan sufijos previos, no sumar como cadenas distintas). Los formatos dinámicos se preservan; las abreviaturas se adaptan a los límites originales.
- La verificación estática reparsea todos los catálogos, coteja límites en bytes, preserva los datos no textuales de cada ficha y conserva los indicadores de efecto.
- La búsqueda independiente de textos CP932 mixtos en .rodata y .data dejó cinco tablas de kana intencionales y una coincidencia binaria. No demuestra cobertura de otros formatos o rutas no ejecutadas.
- Prueba real con PPSSPP 2.0.2 Linux desde partida nueva: tutorial, menú de técnicas (Tajo, Duelo en el aire, Arco oscuro y Zodiaco), ejecución de Zodiaco y menú de fin de turno. Capturas incluidas. No se han probado las 431 técnicas individualmente, ni todas las tiendas, clases, eventos y finales.
- Pendiente: traducción de rótulos gráficos (SKILL, ATTACK, TOTAL DAMAGE, HP/SP y otras etiquetas, incluidos textos japoneses visibles en HUD). El archivo DATA2.DAT es un caché cifrado PGD sin auditoría de su contenido; desactivar la instalación de datos o usar un entorno limpio si se observa texto antiguo. Las cinco tablas kana son datos de los métodos de entrada japoneses y se mantienen.
- No se modificaron gráficos adicionales ni música; los nombres poco identificables son transliteraciones provisionales y las abreviaturas se pueden afinar en QA visual. No se intenta forzar 60 FPS.
 
## Paquete privado
CATALOG_MASTER_A04.tsv es el máster de los catálogos con JP, ES, IDs, offsets, capacidad, bytes y anchura medida; EXE_A04.json, EXE_MIXED_A04.json, MENUS_A03.json y AUX_MENU_A03.json documentan las cadenas residentes y tablas ya integradas. master/GAME_SCRIPT_MASTER_ES_V4.tsv conserva el guion contextual y perfiles/glosario V4.
 
Los scripts A04 se ejecutan dentro de la misma estructura de trabajo que A03: work/v7 con los recursos de A03, work/start.dec, work/start2.raw, work/EBOOT.decrypted.elf, la ISO japonesa de referencia, work/game_script_v2 y work/fontkit. La traducción privada de catálogos se encuentra en catalog_data.py y catalog_overrides.tsv. Ejecutar python build_a04.py para regenerar el parche desde esa estructura; audit_residual.py audita el ELF parcheado. El ZIP incluye fuentes y metadatos, no la ISO, ni la totalidad de insumos binarios A03.
 
Consultar QA_PATCH_A04.json para huellas SHA-256, validaciones y límites del alcance.
