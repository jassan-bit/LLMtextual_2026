import pandas as pd
from pathlib import Path
O=Path("results/phase3e8")
def matrix(done={}):
 rows=[]
 for line in """DOC1|Continuidad de versiones|02ea132|protocol/phase3e8/PLAN.md|integridad|1|-|Contrastar main y huellas|coincidencia completa
DAT1|Pendientes|192|transition.csv|marco|1|DOC1|Cruzar huellas y dictámenes|sin indeterminados
DAT2|Retenciones|101|transition.csv|contaminación|1|DOC1|Auditar causas por fila|sin indeterminados
LIC1|Permisos|29 regímenes|../phase3e7/permissions.csv|reutilización|1|DOC1|Separar restricciones C/D|permiso completo para incorporar
DAT3|Búsqueda exterior|52 DOJ|search.csv|validez externa|1|LIC1|Consultar fuentes no DOJ|nuevas familias certificadas
DAT4|Corpus C|94 XML|sections.csv|fidelidad|2|DOC1|Verificar y extraer JATS|94 XML trazables
DAT5|Material visual|93 con medios|sections.csv|equivalencia|2|DAT4|Serializar y revisar|interpretación equivalente
IND1|Eventos y ventanas|125 grupos|links.csv|independencia|1|DAT1 DAT2|Contrastar entidades y tiempos|vínculos resueltos
DIV1|Concentración|7 emisores|diversity.csv|alcance|1|DOC1|Calcular índices|reproducción del marco
COV1|Cobertura|3 indicios L|coverage.csv|información|1|DOC1|Medir indicadores|seis conteos reproducidos
MAT1|Factibilidad|34 faltantes|grid.csv|sesgo|1|DIV1|Optimizar escenarios|40 escenarios evaluados
EXP1|Distribución|150 máximo|design.csv|precisión|2|MAT1|Comparar diseños|frontera explícita
STA1|Potencia y precisión|S condicional|power.csv|inferencia|2|EXP1|Monte Carlo|error y cobertura
STA2|Criterio S|route63|phase3e8/check.py|comparabilidad|1|DOC1|Probar casos límite|pruebas superadas
EXP2|Congelación A|66 de 100|protocol/phase3e/PLAN.md|selección|1|IND1 LIC1|Validar sorteo|100 elegibles y marco cerrado
HUM1|Instrumento|40%|phase3e8/check.py|cegamiento|1|DOC1|Probar plantilla y muestreo|paquete bilingüe probado
HUM2|Lecturas nuevas|sin abrir|protocol/phase3e/PLAN.md|referencia|1|EXP2|Validar apertura|referencia adjudicada
MOD1|Infraestructura|6 brazos|preflight.ipynb|replicación|2|DOC1|Validar sin pesos|seis preflight completos
MOD2|Comparadores|S exige respaldo|phase3e8/README.md|comparabilidad|2|STA2|Separar por entrenamiento|procedimientos explícitos
MOD3|Ejecución|sin presupuesto|preflight.ipynb|inferencia|3|HUM2 MOD1|Bloquear inferencia|campaña autorizada y verificada
EXP3|Generalización|sin evaluación nueva|phase3e8/README.md|validez|3|MOD3|Definir contrastes|seis resultados
REP1|Costos|1174 previstas|design.csv|viabilidad|2|DAT4|Medir longitudes y escenarios|estimaciones marginales
REP2|Pruebas|estado previo|checks.txt|reproducibilidad|2|STA2|Ejecutar CPU|pruebas e integridad
SEC1|Respaldo previo|6 ZIP|phase3e8/README.md|custodia|1|DOC1|Comprobar recibos|restauración independiente
SEC2|Incremento|nuevo material|phase3e8/README.md|custodia|2|DAT4|Cifrar y probar|restauración independiente
ART1|Artículo|39 páginas reportadas|Overleaf|comunicación|2|STA1|Revisar y compilar|auditoría y compilación
JBK1|Libro|actualización pendiente|jbook/d1-cierre.md|reproducción|2|STA1|Construir y verificar|capítulo compilado
DOC2|Matriz|pendientes dispersos|matrix.csv|control|1|-|Conciliar estados|estados y evidencias
MOD4|Diez candidatos|fuera de alcance|phase3e8/README.md|secuencia|3|EXP3|Mantener cerrados|decisión posterior""".splitlines():
  k,*v=line.split('|')
  action,result,proof,status,limit,user=done.get(k,['—','—','—','PENDIENTE','Sin verificar','—'])
  rows.append([k,*v[:6],'PENDIENTE',v[6],action,result,v[7],proof,status,limit,user])
 df=pd.DataFrame(rows,columns='id problema evidencia archivo importancia prioridad dependencias inicial procedimiento acción resultado aceptación verificación final limitación intervención'.split())
 assert df.id.is_unique
 df.to_csv(O/'matrix.csv',index=False)
if __name__=='__main__':
 if (O/'matrix.csv').exists():raise FileExistsError('Preserve the reviewed matrix')
 matrix()
