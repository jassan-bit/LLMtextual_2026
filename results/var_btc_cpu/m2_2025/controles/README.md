# Controles del aporte textual de Qwen

[Informe](../../../../jbook/controles_m2.md) · [Ejecución original](../conjunto/README.md)

Trabajar en la misma carpeta privada de M2 después de ejecutar la comparación conjunta. Usar Python sin -O. MARKET y LEX apuntan a los archivos daily_2020_2025.csv y risk_lexicon.csv de M1-D. Conservar las salidas locales originales y los módulos de la réplica. No se cargan pesos ni se generan embeddings nuevos.

```sh
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
export PYTHONPATH="$PWD/conjunto:$PWD:$PYTHONPATH"
python controles/contrastes.py "$MARKET" "$LEX"
python controles/resultados.py
python controles/verificar.py "$MARKET" "$LEX"
python controles/figura.py
```

V representa el control de mercado y volumen. D añade el diccionario y R añade el residual. sinB indica exclusión de Bitcoin.com del panel de 2026. solo_factor mantiene el volumen completo. Las etiquetas lag usan historia común recortada. Los archivos agregados muestran ganancias porcentuales, salvo las diferencias explícitas en puntos porcentuales. La pérdida y las excepciones se calculan sobre cuantiles inferiores de retornos porcentuales. El resultado de contrastes.py incluye privado_controles.npz, que debe permanecer fuera del repositorio público. verificar.py reconstruye cada trayectoria diaria del contraste de retrasos y añade la prueba de anulación. 
