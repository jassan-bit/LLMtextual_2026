# Simulación de excepciones y diagnóstico de excesos

[Informe](../../../../jbook/muestra_evt.md) · [Registro](registro.json) · [Tamaño de la prueba en PDF](tamano.pdf) · [Influencia en PDF](influencia.pdf)

![Tamaño empírico del contraste](tamano.svg)

## Reproducción en CPU

Usar las versiones de registro.json y el árbol de código del commit 2d714afb4a6b8ce309f369e46b6b042e4600835a con auditoria_limite y residual_pool. Los insumos privados son pool_reservado.npz del [experimento residual](../residual_pool/README.md), BTC_ASX_717.npz y CAViaR_BTC_exploratorio_717.npz. Se leen los resultados existentes, sin recalibrarlos. En una copia de trabajo definir MUESTRA como ruta absoluta a esta carpeta y ejecutar desde la carpeta de insumos con las aserciones activas.

```bash
export OPENBLAS_NUM_THREADS=1
python "$MUESTRA/monte.py"
python "$MUESTRA/excesos.py"
python "$MUESTRA/control.py"
python "$MUESTRA/figuras.py"
```

El código escribe agregados junto a los programas. figuras.py reproduce las figuras y actualiza el registro usando únicamente las tablas públicas. Los intervalos de simulación en pruebas.csv corresponden al error numérico Monte Carlo. No son bandas de predicción.

| Archivos | Contenido |
|---|---|
| [Nula](nula.csv) y [pruebas](pruebas.csv) | Cuantiles empíricos, tamaño, indicadores, DQ completo archivado y cota de probabilidad |
| [Multiplicidad](multiplicidad.csv) | Ajustes de Holm para doce contrastes y, por separado, para los dos niveles de la base principal en 2026 |
| [Ilustración](ilustracion.csv) | Distribuciones sintéticas de referencia, sin interpretar los instrumentos hipotéticos como pronósticos reales |
| [Envolvente](envolvente.csv) y [archivados](archivados.csv) | Escenarios de la auditoría previa y resultados de las correcciones ya calculadas |
| [Excesos](excesos.csv) y [trimestres](trimestres.csv) | Magnitudes y concentración al 95 % en 2025. Los pesos son fracciones de la suma de excesos relativos |
| [Influencia](influencia.csv) y [permutaciones](permutaciones.csv) | Separación cero para omisiones individuales. Los valores de 1, 4 y 7 definen la brecha máxima entre eventos consecutivos de un grupo |

Semillas reproducibles para cada combinación de año y cola, para los conteos condicionales y para las permutaciones. En estas últimas, i = 0, 1, 2 corresponde respectivamente a AS_M2-L, M0 y M2-L. El control vuelve a usar la semilla de 2026 al 99 % para reproducir las mismas secuencias. Se verifican los estadísticos por mínimos cuadrados, las cotas anteriores, los valores archivados y el contraste de pares contra la expresión combinatoria.
