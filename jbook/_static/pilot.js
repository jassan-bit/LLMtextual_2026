'use strict';
(() => {
const P=window.pilot, q=id=>document.getElementById(id);
if(!P)return;
const put=(k,html)=>{if(q(k))q(k).innerHTML=html};
const fmt4=(x,d=0)=>x==null||x===''?'Sin estimar':Number(x).toLocaleString('es-CO',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct4=(n,d)=>d?fmt4(100*n/d,1)+' %':'Sin denominador';
const plural4=(n,one,many=one+'s')=>fmt4(n)+' '+(n===1?one:many);
const strips=items=>'<div class="stats pilot-stats">'+items.map(([v,k])=>stat(text(v),text(k))).join('')+'</div>';
const opt=(value,label)=>'<option value="'+text(value)+'">'+text(label)+'</option>';
const sel=(id,label,items)=>'<label>'+label+'<select id="'+id+'">'+items.map(row=>opt(...row)).join('')+'</select></label>';
const a=(url,label)=>'<a href="'+text(url)+'">'+text(label)+'</a>';
const N=P.summary;
put('post-hoc','<div class="p-detail"><b>Exploración del formato de salida</b><p>De '+N.requests+' respuestas, '+N.fenced+' empezaron con delimitadores Markdown y '+N.closed+' mantuvieron delimitadores en ambos extremos. En '+N.fenced_with_eos+' casos el bloque comenzó con esos signos y el modelo produjo EOS. En '+N.key_absent+' respuestas no apareció ninguno de los cinco nombres de campo requeridos. Los cinco aparecieron en '+N.key_set+'.</p></div>');
const link='https://github.com/jassan-bit/LLMtextual_2026/blob/main/';
const mark=x=>x==='NEst'?'Sin estimar':x;
const chips=(s,cls='')=>'<span class="p-badge '+cls+'">'+text(s)+'</span>';
const num=(x,d)=>Number.isFinite(Number(x))?fmt4(x,d):text(mark(x));
const big=src=>'<div class="longtable p-long">'+src+'</div>';
put('literature-stats',strips([[P.flow.total,'Registros'],[P.flow.assessed,'Informes leídos'],[P.flow.studies,'Estudios incluidos'],[P.flow.pairs,'Estudio y modelo']]));
put('pilot-index','<div class="p-index">'+pages.search.slice(41,53).map(([key,name])=>'<a href="'+key+'.html"><b>'+key.slice(-2)+'</b>'+text(name)+'</a>').join('')+'</div>');
if(q('query-log')){
 put('query-log','<div class="efilters">'+sel('query-key','Consulta',P.queries.map(r=>[r.query_id,r.query_id+' · '+r.domain]))+'</div><div id="q-result" aria-live="polite"></div>');
 function query(){
    const r=P.queries.find(t=>t.query_id===q('query-key').value);
    const rr=P.records.filter(v=>v.query_id===r.query_id);
    put('q-result','<div class="p-detail"><b>'+text(r.source)+' · '+text(r.fields)+'</b><p>'+text(r.query)+'</p><p>'+text(r.scope)+' · '+text(r.exported)+' exportados · '+a('pilot/review/'+r.file,'Ver CSV')+'</p></div>'+
      (rr.length?big(table(['Registro','Trabajo o recurso','Estado','Razón'],rr.map(v=>[text(v.id),a(v.url,v.title),text(v.status),text(v.reason+(v.link?' · '+v.link:''))]))):'<p>Sin registros exportados en esta consulta.</p>'));
 }
 q('query-key').value='Q07';q('query-key').onchange=query;query();
}
if(q('studies-matrix')){
 put('studies-matrix','<div class="efilters">'+sel('study-key','Estudio',[['','Todos'],...P.studies.map(v=>[v.study,v.study+' · '+v.authors])])+sel('level-key','Identificación',[['','Todas'],['versión','Versión identificable'],['familia o alias','Familia o alias']])+'<label>Modelo o tarea<input id="model-key" placeholder="Ej. Qwen" type="search"></label></div><div id="study-result" aria-live="polite"></div>');
 function matrix(){
   const vv=q('study-key').value,lv=q('level-key').value,query=q('model-key').value.toLowerCase().trim();
   const rows=P.matrix.filter(r=>(!vv||r.study===vv)&&(!lv||lv===r.version_level)&&[r.model,r.task,r.corpus].join(' ').toLowerCase().includes(query));
   const heading='<div class="dhint">'+plural4(new Set(rows.map(x=>x.study)).size,'estudio')+' · '+plural4(rows.length,'celda')+(rows.length?'. Expande el modelo para consultar el diseño.':'')+'</div>';
   put('study-result',heading+(rows.length?big(table(['Trabajo','Modelo y diseño','Métrica y valor','Localizador'],rows.map(r=>[
     a(r.url,r.study)+'<small>'+text(r.corpus)+' · '+text(r.lang)+'</small>',
     '<details><summary>'+text(r.model)+'</summary><p>'+text([r.version_level,r.task,r.size,r.unit,r.partition,r.context,r.risk].join(' · '))+'</p></details>',
     '<b>'+text(r.value.replace('.',','))+'</b><small>'+text(r.metric)+'</small>',text(r.location)]))):'<p>Sin celdas con este filtro. Prueba con una familia o con otro estudio.</p>'));
 }
 ['study-key','level-key','model-key'].forEach(id=>q(id).oninput=matrix);matrix();
}
put('model-pilot',table(['Modelo y revisión','Parámetros','Contexto','Pesos a 16 bits','Licencia'],P.models.map(r=>[
 a('https://huggingface.co/'+r.modelo+'/tree/'+r.revision,r.id+' · '+r.revision.slice(0,10)),fmt4(r.parametros),fmt4(r.contexto),fmt4(r.GB_16,3)+' GB',text(r.licencia)])));
put('val-profile',strips([['17','Historias'],['422–3.076','Palabras por texto'],['1.603','Mediana de palabras'],['1.097','Oraciones en total']]));
const label=r=>text(r.model)+'<small>'+text(r.revision.slice(0,12))+'</small>';
put('pilot-perf',table(['Modelo','S','DE','IC 95 %','F1 eventos','Macro-F1','MAE','Cobertura','Fidelidad'],P.performance.map(r=>[label(r),text(mark(r.S)),text(r.SD),...['CI95','events_F1','macro_F1','ordinal_MAE'].map(k=>text(mark(r[k]))),num(r.coverage,4),num(r.quote_fidelity,4)])));
put('pilot-costs',table(['Modelo','Tokens E / S','p50 (s)','p95 (s)','Pico (GiB)','Costo / 1.000','Fallos','Reintentos'],P.costs.map(r=>[label(r),r.input_tokens==='Sin ejecutar'?'Sin ejecutar':num(r.input_tokens,0)+' / '+num(r.output_tokens,0),num(r.p50_s,1),num(r.p95_s,1),num(r.RSS_GiB,2),text(mark(r.cost_1000)),num(r.format_failures,0),num(r.retries,0)])));
put('pilot-pairs',table(['Par','Diferencia','IC 95 %','p bruto','p Holm','Frente a δ','Conclusión'],P.contrasts.map(r=>[r.left+' − '+r.right,...['difference','CI95','p','p_holm','versus_margin','decision'].map(k=>text(mark(r[k])))])));
put('pilot-outcome',strips([[N.requests,'Ventanas principales'],[N.at_limit,'Límite alcanzado'],[N.bad_windows,'Ventanas inválidas'],[N.valid_documents+' / '+N.documents,'Documentos válidos']]));
put('pilot-times','<p>El tiempo total de generación de la corrida principal fue de <b>'+fmt4(N.main_sec/60,1)+' minutos</b>. Los tiempos de servicio por documento tuvieron media de '+fmt4(N.average,1)+' s y desviación estándar de '+fmt4(N.sd,1)+' s. Su coeficiente de variación fue de '+pct4(N.sd,N.average)+'. Esta dispersión refleja diferencias de longitud y lote dentro de una sola corrida.</p>');
put('pilot-control','<p>De los '+N.control+' mensajes repetidos, '+N.same_raw+' produjeron exactamente el mismo texto y '+N.same_status+' mantuvieron su estado de validación. '+(N.comparable?'En '+N.comparable+' pares analizables coincidieron '+N.same_schema+' estructuras.':'Ningún par admitió una comparación completa de decisiones estructuradas.')+' El control consumió '+fmt4(N.control_sec/60,1)+' minutos adicionales.</p>');
put('pilot-conclusion','<div class="p-detail"><b>Resultado de B1 en validación</b><p>'+N.valid_documents+' de '+N.documents+' documentos produjeron las cinco decisiones válidas. De '+N.requests+' ventanas, '+N.fenced+' empezaron con delimitadores Markdown y '+N.at_limit+' agotaron la reserva. Estas causas pueden coexistir. Hay '+N.blank+' respuestas vacías.</p><p><strong>S del referente sigue sin estimar.</strong> No se adjudicaron los grados ni la suficiencia de la evidencia. Los otros dos sistemas no se ejecutaron.</p></div>');
if(q('request-explorer')){
 put('request-explorer','<div class="efilters">'+sel('request-id','Inspeccionar una solicitud',P.logs.map((r,i)=>[String(i),r.version.slice(0,10)+' · '+r.span+' · '+(r.run==='main'?'principal':'control')]))+'</div><div id="request-meta" aria-live="polite"></div>');
 function inspect(){
   const r=P.logs[+q('request-id').value];
   put('request-meta','<div class="p-detail"><b>'+text(r.model_id)+' · '+text(r.status)+'</b><p>'+text(r.utc)+' · '+r.input_tokens+' tokens de entrada · '+r.output_tokens+' de salida · '+text(r.stop)+'</p><small>SHA-256 de la solicitud</small><code>'+r.request_hash+'</code><small>SHA-256 de la respuesta</small><code>'+r.output_hash+'</code></div>');
 }
 q('request-id').oninput=inspect;inspect();
}
if(q('margin-lab')){
 put('margin-lab','<div class="p-detail"><b>Ejercicio hipotético · sin datos de desempeño</b><label>Valor ilustrativo de S <output id="star-value"></output><input type="range" min="0" max="100" value="65" id="star" step="1"></label><div id="lab-values" aria-live="polite"></div></div>');
 function margin(){
  let v=+q('star').value;
  q('star-value').textContent=fmt4(v/100,2);
  put('lab-values',strips([1,2,3,5].map(i=>[v+i>100?'Inviable':fmt4((v+i)/100,2),'δ = '+fmt4(i/100,2)])));
 }
 q('star').oninput=margin;margin();
}
put('pilot-references',P.studies.map(s=>'<div class="p-ref"><strong>'+s.study+'</strong><div>'+a(s.url,s.title)+'<small>'+text(s.authors)+' · '+s.year+' · '+text(s.venue)+' · '+text(s.status)+'</small></div></div>').join(''));
if(q('pilot-checklist')){
 put('pilot-checklist','<div class="efilters">'+sel('p-state','Estado del requisito',[['','Todos'],...['Ejecutado','Parcial','Documentado','Pendiente'].map(x=>[x,x])])+'</div><div id="p-checks" class="longtable"></div>');
 function checks(){
 const chosen=q('p-state').value;
 put('p-checks',table(['Guía','Requisito','Evidencia','Estado y pendiente'],P.checks.filter(r=>!chosen||r.Estado===chosen).map(r=>[text(r['Sección'])+'<small>Pág. '+r['Página']+'</small>',a('e1-'+r['Capítulo']+'.html',r.Requisito),a(link+r['Archivo o enlace'],r.Evidencia),chips(r.Estado,r.Estado==='Ejecutado'?'ok':'')+'<small>'+text(r.Pendiente)+'</small>'])));
 }
 q('p-state').oninput=checks;checks();
}

if(q('pilot-board')){
 const date=Object.fromEntries(P.docs.map(v=>[v.version,v.date]));
 const model=P.models.map(x=>[x.id,x.id+' · '+x.modelo.split('/')[1]]);
 const chooses=sel('pb-stage','Muestra',[['main','Validación · piloto'],['control','Control repetido'],['test','Prueba independiente']])+sel('pb-model','Modelo',model)+sel('pb-doc','Documento',[['','Todos'],...P.docs.map(d=>[d.version,d.date+' · '+d.words+' palabras'])])+sel('pb-stop','Parada',[['','Todas'],['límite','Límite'],['EOS','EOS']])+sel('pb-format','Formato',[['','Todos'],['b','Con delimitadores'],['p','Sin delimitadores'],['ok','Solo válidas']]);
 put('pilot-board','<div class="dhead"><strong>Solicitudes y errores</strong><button id="p-reset" type="button">Restablecer filtros</button></div><div class="efilters" id="p-filters">'+chooses+'</div><div id="p-contents" aria-live="polite"></div>');
 function update(){
  const v=k=>q('pb-'+k).value, stage=v('stage'),id=v('model'),cond=v('format'),unavailable=id!=='B1'||stage==='test';
  for(const f of ['doc','stop','format'])q('pb-'+f).disabled=unavailable;
  if(unavailable){
    put('p-contents','<div class="p-detail"><strong>'+(stage==='test'?'Reserva cerrada':'Acceso restringido')+'</strong><p>'+(stage==='test'?'Las cohortes de 2025 y 2026 se conservan para la confirmación independiente. Esta vista no contiene sus juicios.':'No hay solicitudes ejecutadas de '+id+'. La consulta a los archivos del proveedor devolvió HTTP 401.')+'</p></div>');return;
  }
  const rows=P.logs.filter(r=>r.model===id&&r.run===stage&&(!v('doc')||r.version===v('doc'))&&(!v('stop')||r.stop===v('stop'))&&(!cond||(cond==='b'&&r.fenced)||(cond==='p'&&!r.fenced)||(cond==='ok'&&r.status==='válida')));
  if(!rows.length){put('p-contents','<p class="p-detail">Ninguna solicitud coincide con los filtros. Prueba con otro documento o restablece la selección.</p>');return}
  const uniq=k=>new Set(rows.map(r=>r[k])).size;
  const count=fn=>rows.filter(fn).length;
  const batches=new Map(rows.map(r=>[r.batch,r.batch_sec]));
  const indicators=[['Con delimitadores',count(r=>r.fenced)],['Límite de salida',count(r=>r.stop==='límite')],['Fin de secuencia',count(r=>r.stop==='EOS')],['Formato inválido',count(r=>r.status!=='válida')]];
  let html=strips([[uniq('version'),'Documentos'],[rows.length,'Ventanas'],[fmt4(sum(rows.map(r=>r.input_tokens))),'Tokens de entrada'],[fmt4(sum(rows.map(r=>r.output_tokens))),'Tokens de salida']]);
  html+='<p class="dhint">'+plural4(batches.size,'lote')+' · '+fmt4(sum([...batches.values()]),1)+' segundos de generación compartida · '+plural4(uniq('group'),'grupo documental','grupos documentales')+'</p>';
  html+='<div class="hbars p-bars"><b>Porcentaje sobre las ventanas seleccionadas</b>'+indicators.map(([k,n])=>'<div><span>'+k+'</span><i><em style="width:'+100*n/rows.length+'%"></em></i><strong>'+pct4(n,rows.length)+'</strong></div>').join('')+'</div>';
  html+='<p class="dhint">Los indicadores de formato y parada pueden coincidir en una misma respuesta.</p>';
  rows.sort((a,b)=>date[a.version].localeCompare(date[b.version])||a.window-b.window);
  html+=big(table(['Corte UTC','Oraciones','Entrada','Salida','Parada','Contrato','Lote'],rows.map(r=>[date[r.version]+'<small>'+r.version.slice(0,10)+'</small>',r.span,fmt4(r.input_tokens),fmt4(r.output_tokens),chips(r.stop,r.stop==='EOS'?'ok':''),text(r.status),r.batch])));
  put('p-contents',html);
 }
 q('p-filters').onchange=update;q('p-reset').onclick=()=>{q('p-filters').querySelectorAll('select').forEach(el=>el.selectedIndex=0);update()};update();
}
})();
