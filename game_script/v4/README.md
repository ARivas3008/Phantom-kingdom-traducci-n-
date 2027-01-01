# Phantom Kingdom Portable — V4 / A01 experimental

Primera versión funcional del TALK español fundada exclusivamente en la ISO japonesa aportada. Aplicar el xdelta a la ISO original, no sobre otro parche. No se distribuye la ISO. SHA-256 base: `c4bcdb7eb0c25a268b5cacc37e716d06d606a2db62bb00385af7d3bb01d23734`.

## Auditoría lingüística
5081 registros en 582 escenas: 4991 textos traducidos y 90 registros de maquetación. 854 indicadores contextuales revisados, 547 registros antes pendientes cotejados, 161 correcciones V4, otras 15 condensaciones de 6 conversaciones NPC por los límites del motor. Glosario de 62 términos; 39 perfiles de voz utilizados (incluye roles/dinámicos, no 39 personajes confirmados). Las atribuciones probables y las grafías editoriales se etiquetan explícitamente. La cronología deriva de los índices del original y no de una partida exhaustiva de todas las rutas.

## Límites y tipografía
* Rutina TALK 08899bc4: 0x38 (56 bytes / 448 bits) por línea; copia por parejas en 0889a268–0889a278. Máximo seguro 54 bytes / 432 bits de carga, NUL, un byte libre. Tres líneas normales. SCRIPT 0x32 usa strcpy en 0889df64 sobre el mismo stride 0x38.
* ASCII de un byte y caracteres españoles con alias F6 de dos bytes. Relleno par al final; no se permite 0x41 en la primera posición de una pareja, pues invocaría sustitución de variable. 54 bytes y 326 px (incluido relleno) son límites independientes, elegidos conservadoramente.
* FontB A09AZ se usó como referencia de medidas, espacio de 3 px y tabla de clases/pares. Se conserva el atlas 4 bpp de Phantom Kingdom; 20 alias nuevos (18 signos/letras y A/@ por controles), matriz derivada de 1399 pares no nulos, recortados según colisión de píxeles nativos. No se importan direcciones MIPS de Disgaea ni se usa IA gráfica.
* Hook 0890dfdc calcula avance nativo y kerning en el renderizador general 0890d428; 0890d590 ajusta separación de palabras. Se añadió un PT_LOAD dedicado tras memoria original, y se relocalizó EBOOT dentro de ISO. Se usa EBOOT descifrado.
* 15 controles de continuación 02 añadidos para evitar desbordes y 6 instrucciones de texto 32 adicionales para dividir líneas del SCRIPT. Las demás instrucciones de control y sus operandos se mantienen, comprobado mediante reparseo de las cuatro tablas.
* A01 se probó con PPSSPP Headless 2.0.2, en arranque normal y primera escena, opciones del tutorial y primer ataque; se verificó el render de signos/acentos, texto de varias líneas y avance narrativo. No es un recorrido total; PSP real, PPSSPP Android, todas las ramas, NPC y finales necesitan prueba.

## Alcance
TALK.DAT 4137; PEOPLETALK.DAT 781; TOWNTALK.DAT 104; SCRIPT.DAT 59 (filas originales cubiertas). Este primer parche NO traduce todavía recursos de interfaz, nombres/descripciones ajenos a los cuatro recursos, cadenas del ejecutable ni subtítulos prerenderizados. El vídeo de introducción y carteles pueden seguir en japonés.
El inventario auxiliar conserva la trazabilidad.

## Reproducibilidad
Se incluyen códigos del extractor, compresor, fuente y reinserción; no la ISO ni EBOOT ni atlas originales. Use la ISO original en `work/`, `work/EBOOT.decrypted.elf` y el volcado de desensamblado PPSSPP `work/re-out/PK_PSP/`. Extraiga `work/start.dec` y los archivos FONT con `python work/v4/prepare_inputs.py`. Después:
1. `python work/v4/elf_hook.py` (incluye font.py).
2. `python work/v4/build_a01.py`.
3. `python work/v4/validate_a01.py`.
El generador conserva las fuentes originales y emite un xdelta VCDIFF, reconstruye y vuelve a leer los cuatro recursos. El máster está dentro de `work/v4/master/`; `GAME_SCRIPT_ES_V4.md` indexa capítulos, extras y finales.
