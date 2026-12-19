# Reserva temporal y protocolo de VaR para 2027

**Diseño congelado el 18 de diciembre de 2026. Reserva pendiente de activación.** Se verificaron los archivos de desarrollo sin estimar modelos. No hay una muestra histórica de confirmación lista en el panel disponible.

| Periodo objetivo | Fechas | Titulares | Estado |
|---|---:|---:|---|
| 23 abril a 31 diciembre de 2024 | 253 | 2.077 | Calibración textual |
| 2025 | 365 | 3.845 | Desarrollo examinado |
| Enero a agosto de 2026 | 243 | 3.986 | Desarrollo examinado |
| Septiembre a diciembre de 2026 | 122 | Pendiente | Transición |
| 2027 | 365 | Futuro | Reserva condicionada |

La comparación principal enfrenta **M2-Q y M2-L al 95 %**. Ambos añaden una señal a mercado, volumen y diccionario, con los mismos titulares y filtro lingüístico. La dirección procede de Qwen en M2-Q y de TF-IDF en M2-L. El contraste mide cuánto cambia la pérdida al sustituir una representación por la otra. M0 usa solo mercado, M1 añade volumen y M1-D incorpora diccionario. M2-C evalúa el acuerdo de horizonte entre Qwen y el filtro. La [réplica semántica](replica_abstencion.md) aconseja interpretar con cautela ese último modelo.

Se fija una reducción mínima del 1 % de la pérdida cuantílica media con límite inferior del intervalo del 95 % mayor que cero. Las demás comparaciones son descriptivas. El análisis del 99 % es exploratorio por la escasez esperada de excepciones.

El cierre técnico debe preceder a las 00:00 UTC del 31 de diciembre de 2026. Siguen pendientes la continuidad operativa, la comprobación de rango y del caso M0, el sellado del ejecutor y la validación semántica externa exigida para una lectura confirmatoria. No se ha iniciado la captura diaria. La lectura de resultados se reserva hasta finalizar 2027.

[Protocolo completo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/protocolo_2027/README.md) · [Especificación y versiones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/protocolo_2027/diseno.json) · [Inventario](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/protocolo_2027/inventario.csv) · [Auditoría](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/protocolo_2027/auditar.py) · [Verificador](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/protocolo_2027/verificar.py)
