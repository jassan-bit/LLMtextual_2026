# M2-LQ y contribución incremental de Qwen

[Informe](../../../../jbook/incremental_m2_lq.md) · [Métricas](metricas.csv) · [Contrastes](contrastes.csv) · [Control](control.csv)

![Ganancia condicional de añadir Qwen](comparacion.svg)

Usar el árbol de M2 con operativo, regimen y m2_lq del commit base b517c087d3724b563c8c9203b5c072a92b270082. En una carpeta privada de trabajo reunir las entradas del [diagnóstico por régimen](../regimen/README.md), incluyendo prev.csv y los dos archivos privados. Añadir [ajustes.csv](../exploratorio/ajustes.csv) y [perfil.csv](../exploratorio/perfil.csv) sin cambiar los saltos de línea. Definir INC como la ruta absoluta del directorio incremental del repositorio. Usar una copia de trabajo que admita regenerar las tablas.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$INC/estimar.py"
python "$INC/evaluar.py"
python "$INC/verificar.py"
python "$INC/figura.py"
```

El archivo privado CAViaR_M2_LQ_717.npz contiene dos matrices con 717 filas ordenadas desde el 1 de enero de 2025 y columnas q05 y q01. M2-LQ elige persistencia propia. LQ_rho_L selecciona la solución con persistencia archivada de M2-L. La primera orden regenera el archivo en el directorio de trabajo. El repositorio contiene solo código y agregados.

En ajustes_lq las pendientes de L y Q se expresan por unidad original dentro de los límites de recorte. activas cuenta las desigualdades con holgura absoluta hasta 10⁻⁸. recortes cuenta fechas con al menos una columna recortada. perfil_lq contiene los objetivos internos de las cinco persistencias. En metricas, alfa es la cola inferior y los valores p se interpretan como diagnósticos. Los campos vacíos indican pruebas no estimables o ausencia de excepciones. En contrastes las ganancias se calculan antes de redondear. Los intervalos son percentiles de 5.000 remuestreos circulares con semilla 20261218, sin reestimar parámetros en cada réplica. Los grupos de volatilidad en subgrupos.csv siguen el diagnóstico precedente.
