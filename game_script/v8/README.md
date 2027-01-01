# A05 — primera fase gráfica de Phantom Kingdom Portable (01/01/2027)

Parche acumulativo experimental para aplicar a la ISO japonesa original. Conserva la localización, tipografía, ejecutable y limitador nativo de A04. No contiene imágenes generadas por IA.

## Transformación
- 132 rótulos en nueve atlas IMY: ICON, MES_MJ, NIS_LOGO, NUMBER_2, SYS_ICON, SYS1, SYS3, SYS4, SYS5.
- Cada texto se compone a 10× en RGBA, se ajusta a las coordenadas del rótulo original, se reduce con Lanczos y se proyecta sobre los índices de color de la CLUT original.
- Se preservan todos los píxeles exteriores a las regiones autorizadas, las dimensiones, el formato de 4/8 bpp, las paletas completas, el orden de índices y la disposición de los atlas. Los números, ornamentos, símbolos físicos y otros gráficos no se redibujan.
- Los 33 recursos de DSARC se reparsean. 24 intactos; los 12 segmentos START2 conservan las longitudes originales; el contenedor completo sigue ocupando 2.933.248 bytes.
- El VCDIFF se reconstruye y se verifica por comparación de toda la ISO contra A05.

## Prueba real
PPSSPP 2.0.2 Linux, partida nueva, 265 segundos emulados; título, diálogo, tutorial, menú de técnicas y ataque Zodiaco. Se observan PV, PE, ATQ, Coste PE y DAÑO TOTAL. Sin evaluación de todas las rutas o dispositivos.
Los banners y otros atlas se validaron mediante decodificación y vista nativa; no todos fueron capturados en gameplay. ATTACK y 武器 siguen visibles en la prueba. Restan galería, guardado, otros rótulos de efectos y objetos, y segunda pasada de comprobación visual de traducciones compactas. Se conserva el nombre de marca, las abreviaturas físicas y los símbolos ambiguos. No se reintroduce el parche defectuoso de 60 FPS.

## Reproducir
Python 3, Pillow, NumPy, SciPy y fuentes URW Base35 (Nimbus Sans/Roman). Desde el directorio de trabajo v8:
1. python extract_graphic_assets.py /ruta/ISO_JP.iso para producir original/ y ../start2.raw.
2. python graphic_labels.py y python icons.py para producir hq/, preview/, native/ y el manifiesto.
3. En el árbol de trabajo anterior que contiene A04 y sus herramientas de extracción y VCDIFF, python build_a05.py. No utiliza ninguna ISO inglesa.
4. python make_comparison.py para la comparación de los rótulos.
El material gráfico y el xdelta se conservan en entrega privada, no se incluyen activos de juego en GitHub.
