# Comparación residual con agregación diaria

[Informe científico](../../../../jbook/residual_pool.md) · [Resultados](metricas.csv) · [Contrastes](contrastes.csv) · [Figura PDF](contraste.pdf) · [Registro](registro.json)

![Ganancias frente al mismo agregador léxico](contraste.svg)

## Reproducir en CPU

Trabajar en una copia del árbol existente, con las dependencias de registro.json y las carpetas hermanas tres y regimen del commit aa6f8accbf9d96087ba823a35564d03f2a91ea07. Definir RP como ruta absoluta a esta carpeta. Se puede regenerar la figura y el registro con figura.py sobre los CSV públicos.

Para ejecutar todos los cálculos se necesitan los insumos originales en un directorio privado externo a Git. Los archivos son Titulares_BTC_11053.zip, M2-LL.npz, M2-LG.npz, M2-LL.csv, M2-LG.csv, market.csv, cierres.csv, BTC_transicion_20260901_20261218.zip, CAViaR_BTC_exploratorio_717.npz y BTC_ASX_717.npz. No se descargan ni se ejecutan LLM. Desde el directorio privado y con aserciones activadas ejecutar

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$RP/ejecutar.py"
python "$RP/verificar.py"
python "$RP/figura.py"
```

El archivo pool_reservado.npz se crea o reemplaza en el directorio privado actual. Contiene señales y pronósticos diarios y no debe publicarse. Las tablas y figuras agregadas se escriben junto al código.

- [Integridad](integridad.csv) comprueba la reconstrucción de los ejes sobre las fechas de pronóstico.
- [Calibración](calibracion.csv) contiene el escalado, los coeficientes y el número de recortes de evaluación. La pérdida de calibración suma ambas colas y promedia días.
- [Dualidad](dualidad.csv) comprueba los óptimos con una formulación dual independiente. Se verificaron además las pérdidas, DQ y los intervalos mediante indexación directa.
- [Métricas](metricas.csv) incluye los nueve candidatos y cinco controles. El sufijo Historica identifica el filtro modal original. Los cambios de excepciones cuentan días que difieren respecto a la base.
- [Contrastes](contrastes.csv) contiene 234 filas. La familia principal LLM_vs_TFIDF tiene 12 comparaciones por longitud. Las demás familias comparan con Mean o con los controles. Las ganancias son porcentajes, el ahorro de pérdida está en unidades de pérdida.
- [Omisión mensual](omision.csv) elimina un mes de evaluación a la vez, sin modificar la calibración.
