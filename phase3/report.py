from .adjudicate import *
from reportlab.lib.colors import HexColor
target=Path('phase3/Informe_D1_R1.pdf')
buf=io.BytesIO()
c=canvas.Canvas(buf,pagesize=(595,842))
def txt(x,y,t,size=10,col='#18364b'):
 c.setFont('DV',size);c.setFillColor(HexColor(col));c.drawString(x,y,str(t))
def page(t):
 global y
 if c.getPageNumber()>1:pass
 txt(36,804,'LLM TEXTUAL 2026     /     D1-R1       •       17 DIC 2026',9,'#19766f')
 txt(36,763,t,20);txt(36,28,'CONCORDANCIA INTRAEVALUADOR    /    ANTES DE ADJUDICAR                                      '+str(c.getPageNumber()),8)
 y=729
def p(t,sz=10):
 global y
 for line in simpleSplit(t,'DV',sz,522):txt(36,y,line,sz);y-=sz*1.39
 y-=8
def title(t):
 global y
 y-=6;txt(36,y,t,13,'#13756b');y-=23
def table(cols,rows,width=None):
 global y
 width=width or [522/len(cols)]*len(cols)
 for j,row in enumerate([cols]+rows):
  c.setFillColor(HexColor('#193c55' if not j else '#eaf4f4' if j%2 else '#f5f7fa'));c.rect(36,y-6,522,19,fill=1,stroke=0)
  x=41
  for s,w in zip(row,width):
   val=('NA' if pd.isna(s) else f'{s:.4f}') if isinstance(s,(float,np.floating)) else str(s)
   assert pdfmetrics.stringWidth(val,'DV',8.5)<w-4,val
   txt(x,y,val,8.5,'#ffffff' if not j else '#163149');x+=w
  y-=19
 y-=10
def end():
 assert y>31,y
 c.showPage()
def read(n):return pd.read_csv(O/(n+'.csv'))
def panel(name,keys,labels):
 t=read(name);table(labels,[[r.dim,int(r.n) if pd.notna(r.n) else '—']+[r[x] for x in keys] for _,r in t.iterrows()])
page('Qué se repite y qué cambia')
p('225 de 250 decisiones coincidieron. De ellas, 157 indicaron ausencia de evidencia (NE) en ambas lecturas. Entre los 93 pares con evidencia en al menos una lectura, coincidieron 68 (73,12 %).',13)
title('1   Integridad y composición')
table(['Elemento','Verificación'],[['Documentos','50 textos únicos · 1.700 segmentos · 2017–2024'],['Fuentes','18 DOJ · 11 CFTC · 8 SEC · 7 Optech · 6 FTC'],['Lecturas','Misma persona · 250 pares · 500 justificaciones'],['Custodia','Cadenas, fechas, segmentos, rúbrica y manifiestos cotejados'],['Recuperación','B restaurada con clave activa · prueba externa completa pendiente']], [125,397])
title('2   Distribución de las 250 decisiones por lectura')
table(['Lectura','NE','0','1','2','3'],[['A',157,0,35,25,33],['B',172,0,24,15,39]])
p('B registró 15 decisiones menos con evidencia. Todas las transiciones de presencia fueron hacia NE. No se observó el grado 0. La ausencia de una categoría en este corpus impide medir su reproducibilidad.')
title('Recomendación preliminar · avance condicionado')
p('Continuar con la adjudicación humana. Antes de evaluar modelos se requiere cerrar la referencia, revisar vínculos y certificar el panel de transferencia. El criterio S requiere soporte en cada dimensión. La exactitud global puede favorecer a un sistema que responde NE con frecuencia. Ninguna cifra aquí estima el rendimiento de Qwen, Llama o Gemma.')
p('La principal fortaleza es la trazabilidad de las parejas y del análisis congelado. La principal debilidad es el escaso soporte ordinal fuera de regulación. Se recomienda una segunda persona independiente y más episodios seleccionados sin usar las respuestas de los modelos.')
end()
page('Concordancia por dimensión')
title('3   Cinco categorías · NE, 0, 1, 2 y 3')
panel('nominal',['exact','pe','kappa','AC1','alpha_nominal','excluding00'],['Dim.','n','Acuerdo','Azar κ','κ','AC1','α','Sin NE/NE'])
title('4   Presencia de evidencia')
panel('presence',['exact','kappa','AC1','alpha_nominal','agreement1','agreement0'],['Dim.','n','Acuerdo','κ','AC1','α','Positivo','Negativo'])
p('M mercado · C crédito y contraparte · L liquidez · R regulación · U incertidumbre. All reúne decisiones. Macro promedia dimensiones definidas. Los coeficientes dependen de las distribuciones marginales.')
title('5   Gravedad cuando ambas lecturas aportan evidencia')
panel('ordinal',['coverage','exact','kappa_linear','kappa_quadratic','AC2','alpha_ordinal'],['Dim.','n','Cobertura','Acuerdo','κ lineal','κ cuadr.','AC2','α ordinal'])
p('La estimación ordinal selecciona 78 de 250 pares. Mercado solo tiene un par y liquidez ninguno. Un valor numérico con un solo par es descriptivo y carece de estabilidad inferencial. Macro ordinal excluye L.')
end()
page('Incertidumbre y magnitud del error')
t=read('intervals');f=t[(t.scheme=='family')&(t.dim=='All')]
title('6   Intervalos percentiles del 95 % · 44 familias provisionales')
rows=[]
for _,r in f.iterrows():
 if r.metric in ['exact','kappa','AC1','alpha_nominal','AC2','alpha_ordinal','kappa_quadratic','kappa_linear','mae','rmse','bias']:rows.append([r.level,r.metric,int(r.n),r.value,r.low,r.high,int(r.valid)])
table(['Nivel','Medida','n','Valor','Inferior','Superior','Válidas'],rows,[50,118,50,76,76,76,76])
p('N nominal · E presencia · O ordinal. Cada intervalo por dimensión y sus réplicas válidas e indefinidas se incluyen en intervals.csv. Las estimaciones macro omiten dimensiones indefinidas.')
title('7   Errores sobre pares con dos grados')
panel('ordinal',['mae','rmse','bias','median','within1'],['Dim.','n','MAE','RMSE','B − A','Mediana','±1'])
p('Hubo 68 coincidencias, nueve diferencias de un nivel y una de dos. Ninguna diferencia alcanzó tres niveles. La dirección media positiva se refiere solo a los 78 pares seleccionados.')
end()
page('Segmentos, estabilidad y adjudicación')
title('8   Conjuntos de segmentos principales')
table(['Universo','Pares','Exactos','Jaccard','Dice','Solo A','Solo B'],[[r['set'],r.n,r.exact,r.Jaccard,r.Dice,r.onlyA,r.onlyB] for _,r in read('evidence').head(3).iterrows()])
p('Union exige evidencia de algún lado, joint de ambos y same además igual grado. Los 157 pares vacíos quedan fuera. Cada selección no vacía tiene un solo segmento, por eso coinciden las tres medidas sin solapamientos parciales. De 68 acuerdos numéricos, 22 eligieron segmentos distintos.')
title('9   Sensibilidad del acuerdo nominal')
table(['Esquema','Unidades','Inferior','Superior'],[[r.scheme,r.clusters,r.low,r.high] for _,r in t[(t.dim=='All')&(t.level=='N')&(t.metric=='exact')].iterrows()])
p('Semilla 1701. Cada esquema conserva los cinco juicios por texto y usa 10.000 sorteos. Se agruparon siete boletines con recapitulación y 43 textos individuales. La sensibilidad por alertas une tres pares adicionales. Los bloques circulares usan orden cronológico. Omitir una familia dio 89,80–93,02 %. El tamaño de Kish por peso documental es 27,17 familias equivalentes (2500/92), una medida de concentración.')
title('10   Casos que requieren revisión humana')
table(['Motivo','Cantidad'],[['D1 · presencia',15],['D2 / D3 / D4 · distancia de uno, dos o tres grados','9 / 1 / 0'],['D5 · igual grado con distinto segmento',22],['D6 · revisión de literalidad o atribución',12],['Únicos · cinco solapamientos','54 en 35 textos']], [370,152])
p('Se detectaron 12 incidencias en 518 citas de A. B tuvo 59 alertas en 296 extractos originales y ninguna en 252 tras corrección. Los ajustes formales afectaron 61 justificaciones. Esto mide cumplimiento del formato, sin validar pertinencia económica. Las referencias cruzadas se contabilizan por separado.')
end()
page('Interpretación y límites de uso')
title('11   Desbalance y capacidad de discriminación')
for s in ['Mercado. De 50 pares, 49 son NE en ambas lecturas. La única observación conjunta difiere en dos niveles. La cifra de 98 % no valida la severidad.', 'Crédito y contraparte. Hubo 18 pares graduables y 15 coincidencias numéricas. El margen constante de una lectura produce κ ponderado cero pese a un AC2 alto.', 'Liquidez. Los 45 acuerdos son NE conjuntos. Las cinco diferencias de presencia y la ausencia de pares graduables impiden evaluar la severidad.', 'Regulación. Aporta 44 de 78 pares numéricos y 40 grados iguales. Su κ cuadrático fue 0,9238 (IC 0,8300–0,9830). Su peso eleva la concordancia ordinal conjunta.', 'Incertidumbre. Hubo seis pérdidas de presencia y dos diferencias ordinales. La concentración en un grado limita la interpretación de AC2.']:p(s)
title('12   Amenazas a la validez')
p('El intervalo entre cierre histórico de A y primera entrega de B fue de 17 h 29 min. A se transcribió tras perder las claves anteriores. Su literalidad histórica no admite verificación completa. Asistencia de IA, exposición durante la transcripción, referencias previas y reconocimiento de documentos limitan el cegamiento. Las lecturas de una persona no identifican fiabilidad entre evaluadores.')
p('La concordancia osciló entre 80 y 100 % por bloque de cinco, entre 85 y 92,94 % por tercil de longitud, entre 80 y 98 % por quintil de orden A y entre 84 y 96 % en B. Memoria, aprendizaje y fatiga se confunden con la composición. Optech 71,43 %, DOJ 88,89 %, CFTC 94,55 %, FTC 96,67 % y SEC 97,50 %. Son descripciones de una selección intencional.')
p('McNemar bilateral exploratorio, primer documento cronológico de cada familia, con Holm en cinco dimensiones. El menor p ajustado fue 0,625. No demuestra equivalencia. La agrupación es provisional. Sin manifiesto certificado de E2-CLEAN, la lectura cubre D1 completo. Los paneles secundarios de transferencia requieren membresías verificadas.')
p('La adjudicación conserva ambas versiones. El investigador puede elegir una alternativa o un grado diferente con evidencia. Las alertas D7 y D8 quedan abiertas al juicio humano. No se ejecutaron modelos.')
end()
c.save();doc=fitz.open(stream=buf.getvalue(),filetype='pdf')
for j in range(0,12,2):
 pg=doc.new_page(width=595,height=842)
 for a in range(2):
  f=fitz.open(O/'figures'/f'F{j+a+1:02}.pdf')
  pg.insert_text((32,38+397*a),f'D1-R1    /    FIG. {j+a+1:02}',fontsize=10,color=(.05,.4,.4))
  pg.show_pdf_page(fitz.Rect(24,54+397*a,571,415+397*a),f,0)
doc.save(target,garbage=4,deflate=True)
