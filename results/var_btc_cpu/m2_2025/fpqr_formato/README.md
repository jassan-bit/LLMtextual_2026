# Estabilidad de fPQR al 95 % con tres representaciones

[Informe](../../../../jbook/fpqr_formato.md) · [Protocolo](protocolo.md) · [Decisión](resumen.csv) · [Sensibilidad temporal](sensibilidad.csv)

![Episodios y periodos](comparacion.svg)

## Réplica en CPU

Ejecutar desde M2 con las carpetas fpqr_estabilidad, fpqr_formato, editorial, formato y eventos, el entorno de [formato](../formato/README.md), sus insumos originales y privado_vd608.csv. No hacen falta las selecciones de eventos. Los lectores verifican las huellas de los archivos privados. Conservar las tablas anteriores de fpqr_estabilidad y formato/ejes.csv para la verificación.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m fpqr_formato.piloto
python -m fpqr_formato.verificar
python -m fpqr_formato.sensibilidad
python -m fpqr_formato.figura
```

Los prefijos original, iniciales y tres distinguen los métodos. direccion contiene el centro y el vector unitario agregados de 1.536 coordenadas, con huella en integridad. Las tablas episodios, fuentes, temporal y redundancia conservan las columnas del piloto previo. En sensibilidad, el episodio cero corresponde al panel completo. El verificador reconstruye formato con intercepto, medias por código de fecha, dirección por contraste de medias y PC1 por SVD. Contrasta las tablas originales, las direcciones, las 108 exclusiones de episodios, las nueve de fuentes, los cosenos temporales y las correlaciones con D con tolerancia absoluta de 1e-9. Los indicadores de VD no se vuelven a estimar. Los textos y las puntuaciones individuales quedan fuera de la publicación.
