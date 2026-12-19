# Réplica de alertas futuras

[Informe](../../../../jbook/replica_abstencion.md) · [Protocolo](protocolo.md) · [Alertas](bajistas.csv) · [Horizonte](horizonte.csv)

Desde M2, con los insumos textuales y representaciones del [piloto](../abstencion/README.md), usar una copia de trabajo. La lectura interna privada lectura_replica.txt sustituye la lectura previa. Son 180 códigos en orden de draw, con SHA-256 63523d815156352365e46ac53eaca1e2bcfa573a7bf423aee7d0f1129b3d062f. El módulo muestra imprime titulares si se invoca directamente y solo debe ejecutarse en privado.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m replica_abstencion.evaluar
```

B y D significan baja futura y vigente. A y U indican alza futura y vigente. M indica mezcla y X dirección insuficiente. FP_D, FP_A y FP_U desglosan falsas alertas por referencia. La sensibilidad incluye abstenciones en el denominador. Los intervalos son diferencias frente a Q0. Las celdas vacías en muestra.csv indican medios sin observaciones.
