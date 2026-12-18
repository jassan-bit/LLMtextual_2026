# Controles previos de E3.18

Registro de la verificación local del 18 de diciembre de 2026. Los 25 controles son críticos. Los primeros 20 corresponden a software y datos bajo custodia. Los controles operativos no conceden acceso.

|ID|Comprobación|Se exige|Observado|Estado|Archivo|Acción|
|---|---|---|---|---|---|---|
|1|Integridad|SHA-256 local E3.17 y E3.18|SHA-256 local E3.17 y E3.18|PASS|SHA256SUMS|Conservar control|
|2|Revisión|SHA fijado en E3.17|SHA fijado en E3.17|PASS|config/tokenizer_manifest.json|Conservar control|
|3|Tokenizador|Tres huellas oficiales|Tres huellas oficiales|PASS|tokenizer_audit.py|Conservar control|
|4|Dependencias|Versiones directas|Versiones directas|PASS|requirements.txt|Conservar control|
|5|Plantilla|29 tokens en envoltura vacía|29 tokens en envoltura vacía|PASS|tokenizer_audit.py|Conservar control|
|6|Etiquetas|A/B estables en las cinco dimensiones|A/B estables en las cinco dimensiones|PASS|tables/label_candidates.csv|Conservar control|
|7|IDs|32 y 33|32 y 33|PASS|config/label_token_ids.json|Conservar control|
|8|Entradas medidas|Máximo base dentro de 6144|Máximo base dentro de 6144|PASS|tables/lengths.csv|Conservar control|
|9|Alineación sintética|Ambos sentidos de padding|Ambos sentidos de padding|PASS|raw_logits.py|Conservar control|
|10|Estabilidad|200 vectores dentro de tolerancia|200 vectores dentro de tolerancia|PASS|tables/numerical.csv|Conservar control|
|11|Esquema|Rúbrica congelada|Rúbrica congelada|PASS|../e317/evidence.schema.json|Conservar control|
|12|Cifrado y recuperación|36 eventos autenticados|36 eventos autenticados|PASS|dry_run.py|Conservar control|
|13|Regresión y límites|65 pruebas sin omisiones|65 pruebas sin omisiones|PASS|tests|Conservar control|
|14|Autorización|Cero unidades y cero llamadas|Cero unidades y cero llamadas|PASS|config/execution_limits.json|Conservar control|
|15|Panel|Mismo compromiso E3.17|Mismo compromiso E3.17|PASS|config/panel_digest.json|Conservar control|
|16|Familias|Cinco familias distintas|Cinco familias distintas|PASS|../e317/plan.py|Conservar control|
|17|Formulario privado|Huella conjunta de cinco PDF|Huella conjunta de cinco PDF|PASS|pilot_gate.py|Conservar control|
|18|Entradas sin referencia|Solo campos previstos|Solo campos previstos|PASS|pilot_gate.py|Conservar control|
|19|Secretos|Sin patrones conocidos en manifiesto|Sin patrones conocidos en manifiesto|PASS|preflight.py|Conservar control|
|20|Bloqueo|Lanzador denegado|Lanzador denegado|PASS|tests/test_gate.py|Conservar control|
|21|Plantilla en producción|Paridad y contexto de cada cita|Sin prueba operativa|PENDING|tokenizer_audit.py|Validar cada prefijo real|
|22|Logits reales|Antes de procesadores|Sin prueba operativa|PENDING|raw_logits.py|Arranque autorizado|
|23|Custodia externa|Recuperación privada y ancla externa|Sin prueba operativa|PENDING|recovery.py|Provisionar destino y clave fuera de GitHub|
|24|Consumo|Tarifa y parada verificadas|Sin prueba operativa|PENDING|budget_controller.py|Integrar telemetría en entorno autorizado|
|25|Ejecución|Permiso separado y versión habilitada|Sin prueba operativa|BLOCKED|pilot_gate.py|Nueva revisión y autorización explícita|
