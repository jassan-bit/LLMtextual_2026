# Control de transición al 18 de diciembre de 2026 UTC

[Informe](../../../../jbook/controles_transicion.md) · [Protocolo preservado](../protocolo_2027/README.md) · [Continuidad](continuidad.csv) · [Medios](medios.csv) · [Matrices](rangos.csv)

La rama de operación es adicional al commit c9e824fcf3c5d8f32a4594a23a1822d261a98e09. El registro no tiene tarea programada. Los datos diarios, noticias y representaciones se mantienen fuera de GitHub.

## Reproducción

Usar una copia privada del directorio M2, dependencias y rutas de [conjunto](../conjunto/README.md), módulos de representación, gal_btc y validar_tiempo accesibles en PYTHONPATH. Se requiere Python con verificaciones activas. Mantener en privado la carpeta privado_transicion. Para replicar desde cero usar las dos exportaciones de [Media Cloud](https://search.mediacloud.org/search?q=Bitcoin%252CBTC%252CXBT&nq=&start=08-31-2026&end=12-17-2026&p=onlinenews-mediacloud&ss=19027%252C294531%252C297880%252C726893%252C792636%252C793983%252C1183304%252C1207118%252C1291418%252C1912653&cs=&any=any&name=Query%201&edit=false) como counts.csv y news.csv en esa carpeta. Recuentos por día y todos los URL, fechas editoriales inclusivas del 31 de agosto al 17 de diciembre. Mantener las copias originales por posibles revisiones del portal. [Referencia de Media Cloud](https://doi.org/10.1609/icwsm.v20i1.42778).

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1
python operativo/mercado.py
python operativo/texto.py "$CSV_DIR" "$CORPUS"
# Solo para reconstruir si se carece del archivo extra.npz
test -f privado_transicion/extra.npz || python operativo/extraer.py
python -m operativo.rango "$MARKET" "$LEXICON"
python -m operativo.pruebas
```

CSV_DIR apunta a las trece exportaciones anteriores, CORPUS al archivo histórico usado para descartar inversiones, MARKET a daily_2020_2025.csv y LEXICON a protocol/risk_lexicon.csv. El paquete privado ya contiene los 1.145 vectores adicionales y su matriz diaria. El alcance de los scripts de descarga y selección queda fijado a este corte. No recogen datos futuros automáticamente.

Mercado usa el [archivo público de Binance Spot](https://data.binance.vision/) y la [consulta de velas diarias](https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1d&startTime=1788220800000&endTime=1797638399999). Contrasta cada último minuto con el cierre diario. La aceptación exige coincidencia completa. Si falta algún archivo, el paso de texto impide completar la réplica. Los hashes de los insumos descargados están en la copia privada.

## Registro preparado

registro.write recibe una carpeta privada exclusiva con permisos 0700, una fecha ISO, seis pares de cuantiles y cinco hashes SHA-256 de procedencia. Cada par contiene q05 y q01 en unidades de retorno. Los hashes corresponden a datos, codigo, parametros, entorno y entrada_textual. Genera una sola transacción SQLite, con hora del sistema en UTC, clave única por fecha y encadenamiento SHA-256. La entrega debe iniciarse y validarse entre las 00:00 y las 00:05 UTC. No admite reescrituras mediante la interfaz. registro.verify verifica la cadena disponible y devuelve la última huella.

Las pruebas utilizan almacenamiento temporal, reloj simulado y predicciones ficticias. No existe una base de pronósticos reales en esta entrega. La cadena local no detecta por sí sola truncamiento final, sustitución completa ni falsificación del reloj. Antes de producción deben anclarse las huellas y horas de recepción externamente en un almacenamiento privado independiente y verificarse continuidad y permisos. Faltan el orquestador diario, la prueba real de latencia de captura y la prueba de cierre integral. No se activó la reserva.
