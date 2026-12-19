# Historia financiera y estabilidad de los excesos de 2025

[Informe](../../../../jbook/historia_financiera.md) · [Figura PDF](historia.pdf) · [Registro](registro.json)

![Historia y estabilidad](historia.svg)

## Reproducción en CPU

Conservar las carpetas hermanas exploratorio y auditoria_limite del commit db1eb0039954dd88b7b115dcd578dd38ab46d33b. Usar las versiones del registro y ejecutar con aserciones activadas desde una carpeta privada con market.csv, pool_reservado.npz, CAViaR_BTC_exploratorio_717.npz y BTC_ASX_717.npz. Definir HFISC como ruta absoluta a esta carpeta de código en una copia de trabajo.

```bash
export OPENBLAS_NUM_THREADS=1
python "$HFISC/auditar.py"
python "$HFISC/verificar.py"
```

Las salidas agregadas se escriben junto al código. Para reproducir únicamente la figura a partir de los resultados públicos, situarse en esta carpeta y ejecutar `python -c "from verificar import figures; figures()"`.

| Datos agregados | Contenido |
|---|---|
| [Calendario](calendario.csv) y [tramos](tramos.csv) | Cierres válidos, retornos, rezagos y segmentos sin interrupción |
| [Ventanas](ventanas.csv) | Capacidad potencial según historia mínima y tratamiento de huecos |
| [Orígenes](origenes.csv) | Cortes mensuales propuestos para 253 pares previos. La reparación hipotética no utiliza precios imputados |
| [Pareto](gpd.csv) | Momentos L de los excesos del 95 % de 2025 y multiplicador descriptivo |
| [Sensibilidad](sensibilidad.csv) | Omisión individual con distancia cero y por grupos con separaciones máximas de 1, 4 o 7 días |

Los resultados no incluyen retornos, pronósticos ni etiquetas individuales. Los calendarios son diseños posibles. No se ejecutó el motor de CAViaR.
