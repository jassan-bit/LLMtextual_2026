# E2 | Revisión independiente de los agregados

[Informe científico](report.md) · [Cuaderno](review.ipynb) · [Métricas](metrics.csv) · [Auditoría](audit.md) · [Contrastes exploratorios](exploratory.csv) · [Manifiesto](SHA256SUMS)

La exactitud máxima fue 64/250. Qwen V4-B2 recuperó 50 ausencias y acertó 14 grados. El diccionario congelado superó a las seis condiciones en detección balanceada. El criterio S sigue sin estimarse. Los resultados describen la muestra evaluada.

Desde la raíz del repositorio, en un entorno Python 3.12 con las dependencias de requirements.txt, ejecutar en CPU

~~~sh
sha256sum -c results/e2_review/inputs.sha256
python scripts/e2_review.py
sha256sum -c results/e2_review/SHA256SUMS
~~~

Comprobar primero el manifiesto de la versión descargada si se desea verificar los originales. El script regenera el manifiesto de salida local. El sistema de fuentes y las bibliotecas pueden cambiar los bytes de las figuras. Las tablas se guardan en CSV y LaTeX con booktabs. La tabla completa es ancha y permite selección de columnas. B1 y B2 junto al nombre de un modelo designan formatos. En archivos con dos campos, model B1, B2 y B3 identifican Qwen, Llama y Gemma.

| Figura | PDF | SVG |
|---|---|---|
| 1. Human reference | [PDF](fig01.pdf) | [SVG](fig01.svg) |
| 2. Predicted labels | [PDF](fig02.pdf) | [SVG](fig02.svg) |
| 3. Exact agreement | [PDF](fig03.pdf) | [SVG](fig03.svg) |
| 4. Dimensions | [PDF](fig04.pdf) | [SVG](fig04.svg) |
| 5. Confusion matrices | [PDF](fig05.pdf) | [SVG](fig05.svg) |
| 6. Format effects | [PDF](fig06.pdf) | [SVG](fig06.svg) |
| 7. Nominal kappa | [PDF](fig07.pdf) | [SVG](fig07.svg) |
| 8. Bootstrap intervals | [PDF](fig08.pdf) | [SVG](fig08.svg) |
| 9. Grade errors | [PDF](fig09.pdf) | [SVG](fig09.svg) |
| 10. Detection errors | [PDF](fig10.pdf) | [SVG](fig10.svg) |
| 11. Paired contrasts | [PDF](fig11.pdf) | [SVG](fig11.svg) |
| 12. Frozen controls | [PDF](fig12.pdf) | [SVG](fig12.svg) |
