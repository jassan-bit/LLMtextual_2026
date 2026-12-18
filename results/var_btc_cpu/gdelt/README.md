# Auditoría GAL y GKG

[Informe](../../../jbook/contraste_gdelt_btc.md). Metadatos de The GDELT Project. Ejecutar desde un directorio local fuera del repositorio con los cuatro scripts, Python 3, pandas, requests y la copia autorizada de corpus_btc_v1.csv. Usar una carpeta de trabajo nueva para evitar mezclar resultados. Se necesita red para leer los lotes. El código verifica la huella del corpus y conserva la caché exclusivamente en el directorio local. No publicar esa caché.

```sh
python gal_btc.py trabajo
python gkg_extra.py trabajo
python regular.py trabajo
python contraste.py trabajo
```

Comparar trabajo/publico con los CSV aquí conservados. lotes.csv registra clave UTC, estado, Last-Modified, SHA-256 del archivo comprimido, filas, errores de lectura controlados, producto y menciones candidatas. Los archivos originales de GAL y GKG pueden cambiar. Un 404 corresponde a una solicitud fallida. Los archivos fuera de muestra no se consultaron.

calendario.csv cubre 1339 días. regular indica día 1 o 15. gap identifica el hueco en la fecha declarada original. candidates cuenta familias por primera fecha declarada hasta 2025. files cuenta objetos legibles por fecha operativa. urls y bitcoin_urls contabilizan enlaces candidatos y con palabra Bitcoin. first_match indica familias con primer par URL y título inequívoco en la muestra. gap_screened cuenta títulos normalizados únicos del filtro adicional solo en días vacíos consultados con éxito. Los vacíos de observación permanecen ausentes. Las columnas de captura no son predictores listos para estimar el VaR.
