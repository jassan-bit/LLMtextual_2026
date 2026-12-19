# Viabilidad de la agregación diaria en CPU

[Informe completo](../../../../jbook/viabilidad_pool.md) · [Registro y versiones](registro.json) · [Sensibilidad PDF](sensibilidad.pdf) · [Solapamiento PDF](solapamiento.pdf)

El código realiza diagnósticos de diseño con datos archivados. No ajusta pronósticos ni ejecuta inferencia.

## Reproducción

Para revisar los agregados y regenerar las figuras en una copia de trabajo, usar las versiones de registro.json y ejecutar python verificar.py en esta carpeta. El comando actualiza la figura de cada diagnóstico en PDF y SVG y el registro de la copia.

Para repetir los cálculos privados se necesita la carpeta hermana tres del commit c6977c425eb1cc3b29e06b30d52d48cff16b564a con procesar.py, pooling.py y ejecucion.json. Reunir en una carpeta local privada las matrices M2-LL.npz y M2-LG.npz, sus dos CSV diarios, Titulares_BTC_11053.zip, BTC_transicion_20260901_20261218.zip, market.csv y BTC_ASX_717.npz. Definir POOL como la ruta absoluta a esta carpeta de código. Ejecutar desde la carpeta de insumos con aserciones activas.

```bash
export OPENBLAS_NUM_THREADS=1
python "$POOL/auditar.py"
python "$POOL/verificar.py"
```

Los resultados agregados se escriben junto al código. El programa no exporta filas individuales. La verificación pública no reemplaza la reproducción desde los insumos restringidos.

| Tabla | Contenido |
|---|---|
| [soporte](soporte.csv) | Días, titulares y excepciones archivadas con posibilidad de variar los pesos |
| [complejidad](complejidad.csv) | Parámetros hipotéticos y bytes de pesos textuales FP32 |
| [denso](denso.csv) | Rango de medias vectoriales originales y verificación del eje |
| [rango](rango.csv) | Rango, condición, palanca y proporción ortogonal de la última columna |
| [solapamiento](solapamiento.csv) | Trimestre 0 usa todo 2025. Controles 0 incluye constante y estado, y 1 incluye además volumen, proporción modal, diccionario y TF-IDF |
| [sensibilidad](sensibilidad.csv) | Concentración y efecto máximo de retirar un titular por día. Mean usa intensidad cero |
| [bloques](bloques.csv) | Diferencias medias de sensibilidad frente a Mean por bloques circulares |

![Sensibilidad](sensibilidad.svg)
![Solapamiento](solapamiento.svg)
