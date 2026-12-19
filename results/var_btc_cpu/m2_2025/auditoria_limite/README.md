# Auditoría del límite de corrección cuantílica

[Informe y demostración](../../../../jbook/auditoria_limite.md) · [Registro](registro.json) · [Cota DQ en PDF](envolvente.pdf) · [Radio en PDF](limite.pdf) · [Separación en PDF](separacion.pdf)

![Cota DQ](envolvente.svg)

## Reproducción en CPU

Usar las versiones registradas y conservar la carpeta hermana [residual_pool](../residual_pool/README.md) del commit e80e8da9366cad69daaebcceeea714f7cd3a1e3d. Las figuras se pueden recalcular a partir de los CSV públicos con figuras.py. El programa también escribe el registro de archivos.

Para reproducir la auditoría completa se requieren los archivos privados pool_reservado.npz del experimento anterior, BTC_ASX_717.npz y CAViaR_BTC_exploratorio_717.npz. Desde la carpeta privada, con AUD como ruta absoluta a esta carpeta de código en una copia de trabajo y aserciones habilitadas, ejecutar en orden

```bash
export OPENBLAS_NUM_THREADS=1
python "$AUD/auditar.py"
python "$AUD/base.py"
python "$AUD/verificar.py"
python "$AUD/figuras.py"
```

Los programas guardan solo agregados junto al código. No se estiman parámetros de CAViaR. Los problemas lineales auxiliares usan solo 2025. El análisis de 2026 usa pronósticos archivados y cotas algebraicas.

| Tablas | Interpretación |
|---|---|
| [Perfil](perfil.csv) y [límite](limite.csv) | Pérdidas de calibración, soluciones auxiliares, normas y precio sombra por unidad de radio |
| [Ajustes individuales](individual.csv) y [dependencia](dependencia.csv) | Contraste con el óptimo compartido al mismo radio. Ahorro positivo significa menor pérdida |
| [Vértice al 99 %](vertice99.csv) | Certificado por gradiente y sensibilidad a omitir días, con el diseño fijo |
| [Bases](base.csv) | Periodo 0 reúne las 717 fechas. La tasa y los intervalos binomiales corresponden a excepciones |
| [Orden](orden.csv) | Margen simétrico seguro y conteo de fechas sin garantía de orden bajo ajustes independientes |
| [Alcance](alcance.csv) | Límites por fecha. La fila universal permite cualquier multiplicador en el intervalo |
| [Envolvente](envolvente.csv) | Las ocho configuraciones posibles de tres indicadores variables, sin identificar las fechas |
| [Pares](pares.csv) | Control combinatorio y simulación condicional de agrupamiento |
