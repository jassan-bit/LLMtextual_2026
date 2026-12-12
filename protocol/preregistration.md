# Prerregistro interno de la extracción textual

## Id

BTC-E1-EXTRACT-20261212-v1

## Fecha

2026-12-12

## Version

1.0 · propuesta anterior a inferencia

## Autor

Jassan Alberto Arteta Chavarro

## Tutor

Lihki Rubio Ortega, sin atribución de aprobación

## Base git

652a874a28561a88ae99ff8011daed72632c2c89

## Estado

Registro interno de diseño. Falta revisión del instrumento, acceso a dos referentes, adjudicación independiente y cierre de revisiones de inferencia.

## Exposicion previa

Se examinaron metadatos y cobertura 2025–2026 y el diagnóstico histórico 2013–2022. El EDA de 2023–2024, los tiempos y la potencia son exploratorios. No existe puntuación de LLM de la reserva.

## Pregunta

¿Cuánto difiere la extracción de cinco grados con evidencia suficiente entre tres referentes congelados en familias nuevas?

## Alcance

Documentos financieros BTC completos en inglés. Muestra temporal disponible de Bitcoin Optech, 2023–2024 para desarrollo, 2025 principal y enero a agosto de 2026 adicional. Otros géneros separados.

## Riesgo critico

Impago o cierre omitido y solvencia inventada. Revisar por separado C3 y L3.

## Unidades

Versión por dimensión. La misma versión se evalúa con cada método. Emparejar por familia de evento, con historia como agrupación provisional.

## Tarea

6.3 extracción de eventos y relaciones con 6.1, 6.4 y 6.5 auxiliares.

## Referencias

- **B1** · Qwen/Qwen2.5-1.5B-Instruct
- **B2** · meta-llama/Llama-3.2-1B-Instruct
- **B3** · google/gemma-2-2b-it

## Candidatos e2

- **M1** · Qwen/Qwen2.5-7B-Instruct
- **M2** · Qwen/Qwen3-4B-Instruct-2507
- **M3** · meta-llama/Llama-3.1-8B-Instruct
- **M4** · mistralai/Mistral-7B-Instruct-v0.3
- **M5** · google/gemma-2-9b-it
- **M6** · google/gemma-3-4b-it
- **M7** · microsoft/Phi-3.5-mini-instruct
- **M8** · microsoft/Phi-4-mini-instruct
- **M9** · allenai/OLMo-2-1124-7B-Instruct
- **M10** · ibm-granite/granite-3.3-8b-instruct

## Primaria

Maximizar media de S, de 0 a 1, según sección 6 del artículo. Igual peso a NE válido y a grado exacto con cita literal y respaldo ciego. Cada dimensión pesa 1/5. Si falta un estrato no es estimable.

## Secundarias

F1 de tuplas y evaluabilidad, MAE ordinal condicionado y cobertura, kappa lineal, exactitud conjunta, validez, contradicción y fidelidad de cita, latencia p95 y costo por mil

## Empate

Costo por documento, latencia p95, identificador en orden natural.

## Delta

0.02

## Sensibilidad

0.01, 0.02, 0.03, 0.05

## Justificacion

Dos puntos de S son dos puntos medios de éxito balanceado. No equivalen a dinero ni a dos aciertos brutos por cada cien noticias. Validar con costo de revisión y error de severidad antes del cierre.

## Pares e1

B1-B2, B1-B3, B2-B3

## Hipotesis

Bilateral por par. H0 diferencia poblacional de S igual a cero. H1 diferencia distinta de cero. Comunicar dirección y diferencia absoluta en puntos, y diferencia firmada.

## Inferencia

10.000 remuestreos emparejados de familias, recalcular razones. IC percentil bilateral 95 % por contraste. Prueba centrada bilateral, Holm sobre los tres p. Si hay una réplica sin soporte, informar la frecuencia y dejar el contraste sin confirmar.

## Sensibilidad dependencia

Con dependencia temporal usar familias ordenadas en bloques circulares de cuatro historias y sensibilidad 2 y 8. Si no hay soporte o bloques suficientes declarar resultado exploratorio. Permutar sistemas dentro de familia solo bajo intercambiabilidad y sin dependencia entre familias.

## Etapas

E2 selecciona en validación, sin abrir reservas. E3 contrasta separadamente contra 14 rivales según sección 8. Abrir un conjunto para E1 exige retirar su carácter independiente para iteraciones. Conservar la reserva conjunta hasta congelar las tres etapas o captar muestra nueva.

## Alpha

0.05

## Nivel ic

0.95

## Replicas

10000

## Semilla

1701

## Potencia

Meta 80 %. Simulación ilustrativa con 25 % de familias numéricas, cinco dimensiones dependientes y discordancia 20 %. Para dos puntos, aproximación de 6.976 familias y comprobación de 7.325. Reestimar tras piloto independiente, sin consultar prueba. No es tamaño definitivo.

## Particion

Primera versión admisible inglesa. Fit hasta junio de 2024 para ajuste, julio a octubre de 2024 para validación, Cal original en noviembre y diciembre para calibración. Excluir fechas fuera de cohorte. Familia previa nunca vuelve a entrar. Si se descubre un evento compartido excluirlo del contraste independiente, registrar impacto y no introducir versiones futuras en ajuste.

## Reserva

Los cinco archivos en protocol/splits fijan listas documentales. Mantener cerrados los juicios de 2025 y 2026. Revisar identidad de eventos antes de abrirlos.

## Exclusiones

Sin permiso, sin cuerpo íntegro, sin primera disponibilidad UTC, idioma distinto, revisiones o grupo ya visto. No excluir errores de predicción.

## Anotacion

Cinco casos de práctica y cuarenta de doble lectura con juicios separados, adjudicación ciega y archivo del desacuerdo. Fuera de la prueba final.

## Abstencion

NE exige motivo. 0 exige respaldo positivo. Sin noticias no hay observación. Un fallo estructural local puntúa cero en su dimensión, fallo global en las cinco. Conservar salida sin reparar.

## Configuracion

Prompt v2 sin ejemplos ni recuperación. Plantilla propia, Granite con sistema fijo. Pesos congelados y decodificación voraz, EOS o reserva de 1.024. Una corrida principal. Sensibilidad de repetición separada. Ventanas comunes por oración con una de solapamiento, deduplicación por ID. Sin reintentos selectivos.

## Software

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, transformers 4.57.3. Ver requirements-eda.txt.

## Hardware

EDA en CPU AMD EPYC 9V74, Linux x86_64. Acelerador y precisión de inferencia por fijar. No se cargaron pesos.

## Presupuesto

Cero llamadas de pago. Como escenario, 172 ventanas de desarrollo para 100 cuerpos y 1.024 tokens de salida por ventana y modelo. Revalidar al disponer de los cinco tokenizadores pendientes. Registrar tokens, tiempo de acelerador, memoria y revisión humana.

## Cambios

Toda modificación posterior exige fecha, responsable, causa, etapa afectada y repetición de las comparaciones alteradas. Ver methodology_log.md.

## Sha256

- **protocol/input_hashes.sha256** · 1f075219a196114f2e12987132520f92ed1b51228c7aeb0a2c0745536aa33741
- **protocol/models.csv** · 04890837800f7b0e7e8b7dfa40c5965022992e2b4aa3df5305c7cccd470aeb4a
- **protocol/rubrica_v2.md** · b6b32fd34ecba052e075971fd75d16129511f370169a1ae64909a753e1bce13e
- **protocol/prompt_v2.txt** · 7de46d2c00222d2d9749422382a2238d30fa0f9bee454c2c45b941d7c259ac34
- **protocol/extraction.schema.json** · 8c82bddead468aaef6bf0deb3daec55ba71ebf8d5514833eff17edc9be2116c1
- **protocol/tokenizers.csv** · f58e8cc5b6b76e6e0daac7550603a7fcf1f4ff91f1b061344eb6abb1bd8aa5f1
- **protocol/split_manifest.csv** · 8001d553366a9356afac61f538ccd39ddbbfb177ad1d4be43b22638528b0cdb8
- **protocol/splits/calibration.csv** · 3049bdc87b83c1309892b63e2acef39ce45cb23bef555bbf6fe5d0e4edb98e35
- **protocol/splits/lineage.csv** · 72015ecaf48bc94091d421c2824922f8cae6c9110f1aca12db8512ec02dfb2d3
- **protocol/splits/test2025.csv** · 5cc804a6a289cd4321e95de908f3b90b95a636b735e24d4e26688cbd8b936bd9
- **protocol/splits/test2026.csv** · c45a22cf03c1aa4a37db272e259820a689160c95cb90ea553a15150c43806d53
- **protocol/splits/train.csv** · c34a4999fae58649e228e989d85fc29d11b532ee59049298363bae0c276db1a6
- **protocol/splits/validation.csv** · 22754bb69a22ae6186a2ac3b16c78010294ffe090a7555cec97558da92f5c2a5

