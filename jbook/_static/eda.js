'use strict';
(() => {
const D=window.eda, el=id=>document.getElementById(id);
const num=(v,d=0)=>v===''||v==null?'—':Number(v).toLocaleString('es-CO',{minimumFractionDigits:d,maximumFractionDigits:d});
const statsRow=a=>'<div class="stats">'+a.map(([k,n])=>stat(text(n),text(k))).join('')+'</div>';
const distinct=(a,k)=>new Set(a.map(r=>r[k])).size;
const avg=(a,k)=>a.length?num(sum(a.map(r=>+r[k]))/a.length,1):'—';
const put=(id,html)=>{if(el(id))el(id).innerHTML=html};
const tbl=(id,keys,rows)=>put(id,table(keys,rows));
const mapStage={train:'Ajuste',validation:'Validación',calibration:'Calibración',test2025:'Prueba 2025',test2026:'Prueba 2026',archive:'Auxiliar DOJ',ajuste:'Hasta 2021',comprobacion:'2022'};
const groups=(a,k)=>[...new Set(a.map(r=>r[k]))].sort();
const tally=(a,k)=>Object.entries(a.reduce((v,r)=>{v[r[k]]=(v[r[k]]||0)+1;return v},{}));
const pct=(n,m)=>m?num(100*n/m,1)+' %':'—';
const opt=(a,title,options,labels={},all=true)=>'<label>'+title+'<select id="'+a+'">'+(all?'<option value="">Todos</option>':'')+options.map(v=>'<option value="'+text(v)+'">'+text(labels[v]||v)+'</option>').join('')+'</select></label>';
const bars=(pairs,title)=>{
  const max=Math.max(1,...pairs.map(a=>+a[1]));
  return '<div class="hbars"><b>'+text(title)+'</b>'+pairs.map(([k,n])=>'<div><span>'+text(k)+'</span><i><em style="width:'+100*n/max+'%"></em></i><strong>'+num(n)+'</strong></div>').join('')+'</div>';
};
if(el('eda-index'))put('eda-index',pages.search.slice(22,41).map(([k,name])=>'<a href="'+k+'.html"><span>'+k.slice(-2)+'</span>'+text(name)+'</a>').join(''));
if(el('dictionary')){
  put('dictionary','<div class="efilters">'+opt('dic-src','Tabla',groups(D.data_dictionary,'tabla'))+'<label>Buscar variable<input type="search" id="dic-term" placeholder="Ej. disponibilidad"></label></div><div id="dic-out"></div>');
  function draw(){
    const a=D.data_dictionary.filter(r=>(!el('dic-src').value||r.tabla===el('dic-src').value)&&clean(Object.values(r).join(' ')).includes(clean(el('dic-term').value)));
    put('dic-out','<p>'+a.length+' de 109 campos · Los faltantes son celdas vacías.</p><div class="longtable">'+table(['Variable y tabla','Tipo y tamaño','Descripción','Unidad','Dominio','Vacíos','Transformación','Uso'],a.map(r=>[text(r.variable)+'<small>'+text(r.tabla)+'</small>',text(r.tipo)+'<br>'+text(r.dimension),...[r.descripcion,r.unidad,r.dominio,num(r.faltantes),r.transformacion,r.uso].map(text)]))+'</div>');
  }
  el('dic-term').oninput=draw;el('dic-src').onchange=draw;draw();
}
if(el('summary-eda')){
  const labels={chars:'Caracteres',clean_chars:'Caracteres normalizados',words:'Palabras',sentences:'Oraciones',mean_word:'Longitud de palabra',mean_sentence:'Palabras por oración',vocab:'Vocabulario',ttr:'TTR',mattr50:'MATTR',hapax:'Hápax',entropy:'Entropía'};
  put('summary-eda','<div class="efilters">'+opt('stat-unit','Magnitud',Object.keys(labels),labels,false)+'</div><div id="stat-out"></div>');
  function draw(){
    const k=el('stat-unit').value;
    tbl('stat-out',['Grupo','n','Media','DE','Mín.','Mediana','P95','P99','Máx.'],D.descriptive.filter(r=>r.by==='series'&&r.measure===k).map(r=>[r.group,r.n,...['mean','sd','min','median','p95','p99','max'].map(c=>num(r[c],3))]));
  }
  el('stat-unit').value='words';el('stat-unit').onchange=draw;draw();
}
if(el('period-eda')){
  const u={year:'Año',quarter:'Trimestre',month:'Mes',week:'Semana',weekday:'Día de la semana'};
  put('period-eda','<div class="efilters">'+opt('p-unit','Frecuencia',Object.keys(u),u,false)+'</div><div id="t-block" class="longtable"></div>');
  function draw(){
    let k=el('p-unit').value;
    tbl('t-block',['Periodo','Días','Versiones','Inglés','Primera EN','Francés'],D.periods.filter(v=>v.unit===k).map(v=>[k==='weekday'?['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][+v.period]:v.period,v.days,v.versions,v.english,v.first_en,v.french]));
  }
  el('p-unit').value='quarter';el('p-unit').onchange=draw;draw();
}
if(el('time-eda')){
  put('time-eda','<div class="efilters">'+opt('corr','Coeficiente',['acf','pacf'],{acf:'ACF',pacf:'PACF'},false)+'</div><div id="lags"></div>');
  function draw(){
    const k=el('corr').value;let a=D.correlation_time.slice(1);
    put('lags','<div class="lagbox">'+a.map(r=>'<button title="Rezago '+r.lag+' · '+r[k]+'" aria-label="Rezago '+r.lag+'"><i style="height:'+Math.abs(+r[k])*1200+'px;'+(+r[k]>0?'bottom':'top')+':50%"></i><span>'+r.lag+'</span></button>').join('')+'</div><p class="readout" id="lag-detail" aria-live="polite"></p>');
    all('.lagbox button').forEach((b,j)=>b.onfocus=b.onmouseover=b.onclick=()=>{el('lag-detail').textContent='Rezago '+a[j].lag+' días · '+k.toUpperCase()+' = '+decimal(+a[j][k],5)});
    all('.lagbox button')[6].onclick();
  }
  el('corr').onchange=draw;draw();
}
tbl('native-table',['Modelo','Media','DE','P90','P95','P99','Máx.','Excesos'],D.token_summary.map(r=>[r.id,...['mean','sd','p90','p95','p99'].map(k=>num(r[k],1)),num(r.max),r.exceden]));
tbl('model-register',['Modelo y ficha','Parámetros, miles de millones','Arquitectura','Tokenizador','Contexto','Entrada útil','Salida propia','Pesos GB a 16 bits','Precisión','Licencia','Acceso'],D.tokenizers.map(r=>['<a href="'+text(r.ficha)+'">'+r.id+' · '+text(r.modelo)+'</a>',num(r.parametros/1e9,2),text(r.arquitectura),text(r.tokenizador),num(r.contexto),num(r.entrada_con_reserva),r.salida_independiente,num(r.GB_16,2),r.precision,r.licencia,r.acceso]));
tbl('dates-table',['ID','Lanzamiento o edición','Corte declarado','Material','Exposición potencial','Incertidumbre','Control propuesto'],D.exposure.map(r=>Object.values(r).map(text)));
tbl('manifest-table',['Partición','Documentos','Versiones','Grupos','Fuentes','Primer corte','Último corte','%','SHA-256 abreviado'],D.split_manifest.map(r=>['<a href="https://github.com/jassan-bit/LLMtextual_2026/blob/main/protocol/splits/'+r.stage+'.csv">'+mapStage[r.stage]+'</a>',r.documents,r.versions,r.groups,r.sources,r.first,r.last,num(r.pct,2),r.sha256.slice(0,12)]));
tbl('drift-table',['Distancia','Valor observado','P95 de referencia','Revisión'],D.drift.map(r=>[r.metric,num(r.value,5),num(r.screen95,5),r.alert==='True'?'Revisar':'Sin alerta']));
if(!el('eda-dashboard'))return;
const docIndex=Object.fromEntries(D.documents.map(r=>[r.version,r]));
const dev=D.documents.map(r=>({...r,kind:r.source==='OP'?'Boletín':'Comunicado'}));
const archive=D.archive_counts || D.archive.flatMap(r=>Object.keys(dims).map(d=>({...r,date:r.fecha_publicacion,signal:d,grade:r[d],source:r.medio_original,stage:r.particion})));
const tokens=D.token_counts.map(r=>({...r,date:docIndex[r.version].date,stage:r.particion}));
put('eda-dashboard','<div class="dhead"><strong>Explorar datos</strong><a href="e1-17.html">Prerregistro en revisión ↗</a></div><div id="dscope" class="seg wrap"></div><div id="dfilters" class="efilters"></div><div id="dresults" aria-live="polite"></div><div class="auditline">5 listas documentales verificadas · 0 cruces de ID · revisión de eventos pendiente</div>');
choose(el('dscope'),['Inventario','Desarrollo','Etiquetas históricas','Tokens'],i=>{
  let data=[D.inventory_by_group,dev,archive,tokens][i];
  if(i===0){
    const views={fuente_id:'Colección',idioma:'Idioma',year:'Año de publicación',genero_documental:'Género',tipo_texto_en_fuente:'Tipo de material',uso_texto:'Permiso'};
    put('dfilters',opt('inv-k','Agrupar por',Object.keys(views),views,false)+ '<div id="pickgroup"></div>');
    function pick(){
      const a=data.filter(r=>r.group===el('inv-k').value);
      put('pickgroup',opt('inv-v','Seleccionar grupo',a.map(r=>r.value)));
      function render(){
        let key=el('inv-v').value,r=key?a.find(z=>z.value===key):data.find(z=>z.group==='all');
        const rows=key?[r]:a;
        put('dresults',statsRow([['Versiones',num(r.versions)],['Historias',num(r.stories)],['Con permiso',num(r.permitted)],['Cuerpos',num(r.full)]])+
          '<p class="dhint">Exceso sobre huellas distintas · '+num(r.versions-r.distinct_hash)+' &nbsp; / &nbsp; Sin cuerpo · '+num(r.missing_body)+' &nbsp; / &nbsp; Medios · '+num(r.outlets)+'</p>'+
          bars(rows.map(z=>[z.value,z.versions]).sort((a,b)=>b[1]-a[1]),'Versiones registradas')+
          table(['Grupo','Historias','Cuerpos','Texto admisible','Sin cuerpo'],rows.map(z=>[text(z.value),num(z.stories),num(z.full),num(z.permitted),pct(z.missing_body,z.versions)])));
      }
      el('inv-v').onchange=render;render();
    }
    el('inv-k').onchange=pick;pick();return;
  }
  if(i!==2)data=data.map(r=>({...r,year:r.date.slice(0,4),month:r.date.slice(5,7)}));
  const fields=i===1?['stage','year','month','source','lang','kind']:i===2?['signal','grade','stage']:['id','stage','year','month'];
  const names={stage:'Partición',year:'Año',month:'Mes',source:'Fuente',lang:'Idioma',kind:'Tipo documental',signal:'Señal',grade:'Grado',id:'Modelo'};
  const labels={...mapStage,...dims,en:'Inglés',fr:'Francés',OP:'Bitcoin Optech',DOJ:'DOJ'};
  put('dfilters',fields.map(k=>opt('d-'+k,names[k],k==='id'?D.token_summary.map(v=>v.id):groups(data,k),labels,k!=='id')).join('')+'<button id="d-clear">Restablecer</button>');
  if(i===3)el('d-id').value='M9';
  function draw(){
    let a=data.filter(r=>fields.every(k=>!el('d-'+k).value||r[k]===el('d-'+k).value));
    if(!a.length){put('dresults','<p class="notice">No hay registros para esta combinación. Restablece los filtros o elige otro periodo.</p>');return;}
    let stats,chart,detail,hint;
    if(i===1){
      stats=[['Cuerpos',num(a.length)],['Historias',num(distinct(a,'story'))],['Media en palabras',avg(a,'words')],['Media en oraciones',avg(a,'sentences')]];
      chart=bars(tally(a.map(r=>({...r,ym:r.date.slice(0,7)})),'ym').sort(),'Cuerpos por mes');
      hint='Fechas distintas · '+distinct(a,'date')+' &nbsp; / &nbsp; Cuerpos sin texto · 0 &nbsp; / &nbsp; Los grupos en francés pueden compartir historia.';
      detail=table(['Fecha','Partición','Fuente','Idioma','Palabras'],a.map(r=>[r.date,mapStage[r.stage],r.source,r.lang,num(r.words)]));
    }else if(i===2){
      const count=rows=>rows.reduce((acc,item)=>acc+(item.n ?? 1),0);
      const total=count(a),ne=count(a.filter(r=>r.grade==='NE'));
      stats=[['Juicios',num(total)],['Dimensiones',num(distinct(a,'signal'))],['NE',pct(ne,total)],['Graduados',num(total-ne)]];
      chart=bars(['NE','0','1','2','3'].map(k=>[k,count(a.filter(r=>r.grade===k))]),'Decisiones por etiqueta');
      hint='Etiquetas históricas provisionales de IA · 2013–2022 · Solo totales por estrato.';
      detail=table(['Partición','Dimensión','Grado','Frecuencia'],a.map(r=>[text(mapStage[r.stage]),dims[r.signal],r.grade,num(r.n ?? 1)]));
    }else{
      const m=D.token_summary.find(r=>r.id===a[0].id), n=a.filter(r=>+r.exceso>0).length;
      stats=[['Solicitudes',num(a.length)],['Media de tokens',avg(a,'tokens')],['Entrada útil',num(m.ventana-1024)],['Exceden',pct(n,a.length)]];
      chart=bars([0,2000,4000,6000,8000,10000].map((lo,j)=>[j===5?'10.000 o más':num(lo)+' – '+num(lo+1999),a.filter(r=>+r.tokens>=lo&&(j===5||+r.tokens<lo+2000)).length]),'Solicitudes por intervalo de tokens de entrada');
      hint='Exceso acumulado · '+num(sum(a.map(r=>r.exceso)))+' tokens. B2, B3, M3, M5 y M6 pendientes de acceso.';
      detail=table(['Fecha','Modelo','Partición','Tokens','Exceso'],a.map(r=>[r.date,r.id,mapStage[r.stage],num(r.tokens),num(r.exceso)]));
    }
    put('dresults',statsRow(stats)+'<p class="dhint">'+hint+'</p>'+chart+'<details><summary>Ver registros filtrados</summary><div class="longtable">'+detail+'</div></details>');
  }
  fields.forEach(k=>el('d-'+k).onchange=draw);
  el('d-clear').onclick=()=>{fields.forEach(k=>el('d-'+k).value=k==='id'?'M9':'');draw()};draw();
});
})();

