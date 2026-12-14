'use strict';
const $=q=>document.querySelector(q);
const all=q=>[...document.querySelectorAll(q)];
const text=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const fmt=n=>Number(n).toLocaleString('es-CO');
const decimal=(n,k=1)=>Number(n).toFixed(k).replace('.',',');
const sum=a=>a.reduce((s,e)=>s+Number(e),0);
const dims={M:'Mercado',C:'Contraparte',L:'Liquidez',R:'Regulatorio',U:'Incertidumbre'};
const pages=window.study;
const D=pages.scores;
const table=(heads,rows)=>`<div class="scroll"><table><thead><tr>${heads.map(h=>`<th scope="col">${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const stat=(n,l)=>`<div><b>${n}</b><span>${l}</span></div>`;
const choose=(el,opts,cb,initial=0)=>{
  el.innerHTML=opts.map((k,i)=>`<button type="button" aria-pressed="${i===initial}">${text(k)}</button>`).join('');
  const buttons=[...el.children];
  buttons.forEach((b,i)=>b.onclick=()=>{
    buttons.forEach((s,k)=>s.setAttribute('aria-pressed',String(k===i)));
    cb(i);
  });
  cb(initial);
};
function menu(show){
  document.body.classList.toggle('opened',show);
  $('#menu').setAttribute('aria-expanded',String(show));$('#veil').hidden=!show;
  if(show) $('#close').focus();
}
$('#menu').onclick=()=>menu(true);
$('#veil').onclick=$('#close').onclick=()=>{menu(false);$('#menu').focus();};
try{if(localStorage.getItem('btc-color')==='night') document.body.classList.add('night');}catch{}
$('#theme').onclick=()=>{let dark=document.body.classList.toggle('night');try{localStorage.setItem('btc-color', dark?'night':'day');}catch{}};
const clean=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function search(){
  let q=clean($('#query').value.trim());
  let result=pages.search.filter(r=>clean(r[2]).includes(q));
  $('#matches').innerHTML=result.map(([key,title,words])=>{
     let i=Math.max(0,clean(words).indexOf(q)-38);
     return `<a href="${key}.html"><strong>${text(title)}</strong><span>${i?'…':''}${text(words.slice(i,i+118))}…</span></a>`;
  }).join('')||'<p>Sin resultados. Prueba con otra palabra.</p>';
}
function openSearch(){menu(false);$('dialog').showModal();$('#query').value='';search();$('#query').focus();}
$('#find').onclick=openSearch;
$('#query').oninput=search;
$('#query').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();$('#matches a')?.click();}};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape')menu(false);
  if(e.key==='/'&&!$('dialog').open&&e.target.tagName!=='INPUT'){e.preventDefault();openSearch();}
});
if($('#summary')){
  const months=Object.values(pages.months), n=sum(months.flat()), en=sum(months.map(x=>x[0])), any=n-sum(months.map(x=>x[3]));
  $('#summary').className='stats';
  $('#summary').innerHTML=stat(fmt(pages.versions),'Versiones de noticias')+stat(fmt(n),'Días de evaluación')+stat(fmt(any),'Días con texto admisible')+stat(fmt(en),'Días con texto íntegro en inglés');
  const tasks=[
    ['corpus','Auditoría del corpus','Se verificaron las fechas, las versiones y el acceso al texto.','Completada','ok'],
    ['piloto','Diagnóstico histórico','Se calcularon los resultados de los controles en 36 familias.','Completado','ok'],
    ['senales','Anotación independiente','La rúbrica v2 requiere revisión y doble lectura.','En revisión','open'],
    ['modelos','Comparación de diez LLM','Falta fijar las revisiones y ejecutar la validación.','Pendiente','wait'],
    ['verificador','Verificador ordinal','El código pasó cinco pruebas. Falta entrenarlo con episodios anotados.','Prototipo','open'],
    ['validacion','Prueba de superioridad','Requiere familias independientes y comparaciones pareadas.','Pendiente','wait']
  ];
  $('#progress').innerHTML=tasks.map(([k,l,d,s,t])=>`<a href="${k}.html"><div><strong>${l}</strong><small>${d}</small></div><span class="badge ${t}">${s}</span></a>`).join('');
}
if($('.coverage')){
 const chart=$('.coverage');
 const names=['Inglés completo','Solo francés¹','Solo titular','Sin texto'];
 const months=['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'];
 chart.innerHTML=`<div class="charttop"><strong>Días por tipo de texto</strong><div class="seg" id="year"></div></div><div class="legend"></div><div class="plot"></div><div class="readout" aria-live="polite"></div><div class="hint">¹ Cuerpo en francés sin cuerpo en inglés. Selecciona una barra para consultar el mes.</div>`;
 choose($('#year'),['Todo','2025','2026'],i=>{
   let keys=Object.keys(pages.months).sort().filter(x=>!i||x.startsWith(String(2024+i)));
   let sums=names.map((_,idx)=>sum(keys.map(k=>pages.months[k][idx])));
   $('.legend').innerHTML=names.map((n,j)=>`<span><i class="c${j}"></i>${n} <b>${sums[j]}</b></span>`).join('');
   const period=key=>months[+key.slice(5)-1]+' '+key.slice(0,4);
   const detail=key=>pages.months[key].map((v,j)=>names[j]+' '+v).join(', ');
   $('.plot').innerHTML=`<div class="axis">${[30,20,10,0].map(n=>`<span style="bottom:${100*n/31}%">${n}</span>`).join('')}</div><div class="bars">${keys.map((key,k)=>{
     const m=+key.slice(5)-1;
     const lbl=(keys.length>12&&k%2!==0)?'':months[m];
     return `<button class="bar" type="button" aria-label="${period(key)}. ${detail(key)}" data-key="${key}">${pages.months[key].map((n,j)=>`<i class="c${j}" style="height:${100*n/31}%"></i>`).join('')}<span class="tick">${lbl}${m===0?'<br>'+key.slice(0,4):''}</span></button>`;
   }).join('')}</div>`;
   const display=(k)=>{
     all('.bar').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.key===k)));
     const v=pages.months[k];
     $('.readout').innerHTML=`<b>${period(k)}</b><span>${v[0]} en inglés</span><span>${v[1]} solo en francés</span><span>${v[2]} solo titular</span><span>${v[3]} sin texto</span>`;
   };
   all('.bar').forEach(b=>{b.onclick=b.onfocus=b.onmouseenter=()=>display(b.dataset.key);});
   display(keys.at(-1));
 });
}
if($('#periods')){
 let label={Fit:'Desarrollo',Cal:'Calibración','2025':'2025','2026':'Ene–ago 2026'};
 $('#periods').innerHTML=table(['Periodo','Días','Algún texto','Primera aparición','Inglés completo'],pages.periods.map(r=>[label[r.period],r.Days,r.Any,r.First,r.English]));
}
if($('#rubric')){
 $('#rubric').innerHTML='<div class="seg wrap" id="signal"></div><div id="criteria"></div>';
 choose($('#signal'),Object.values(dims),i=>{
   const d=Object.keys(dims)[i];
   $('#criteria').innerHTML=table(['Nivel','Evidencia necesaria'],['0','1','2','3','-NE'].map(k=>[`<strong>${d+k}</strong>`,text(pages.rubric[d+k])]));
 });
}
if($('#panel')){
 const families=[...new Set(pages.models.map(r=>r.family))].sort();
 $('#panel').innerHTML=`<div class="charttop"><div class="seg" id="roles"></div><label class="field"><span class="sr">Familia</span><select id="family"><option value="">Todas las familias</option>${families.map(f=>`<option>${text(f)}</option>`).join('')}</select></label></div><div id="models"></div>`;
 let role='candidate';
 const refresh=()=>{
   const models=pages.models.filter(m=>m.role===role&&(!$('#family').value||m.family===$('#family').value));
   $('#models').innerHTML=models.length?table(['ID','Familia','Modelo y ficha','Estado'],models.map(r=>[`<strong>${text(r.id)}</strong>`,text(r.family),`<a href="${text(r.model_card)}" rel="noopener" target="_blank">${text(r.model_id.split('/')[1])}</a>`,r.status==='proposed'?'Propuesto':text(r.status)])):'<p>Esta familia no tiene modelos en este grupo.</p>';
 };
 choose($('#roles'),['Candidatos (10)','Referencias (3)'],i=>{role=i?'reference':'candidate';$('#family').value='';refresh();});
 $('#family').onchange=refresh;
}
if($('#diagnostic')){
  $('#diagnostic').innerHTML='<div id="control" class="seg wrap"></div><div class="stats" id="pilotnumbers" aria-live="polite"></div>';
  choose($('#control'),['Siempre NE','Logística directa','Dos etapas'],i=>{
     let r=D[['always_NE','linear','two_stage'][i]].find(v=>v.dim==='all');
     $('#pilotnumbers').innerHTML=stat(decimal(+r.accuracy*100,2)+' %','Exactitud global')+stat(r.TP+' / '+(+r.TP+ +r.FN),'Evaluables detectados')+stat(r.numeric_exact+' / '+(+r.TP+ +r.FN),'Grados correctos')+stat(r.FP,'Falsas alarmas');
  });
  $('#grades').innerHTML='<div class="seg wrap" id="split"></div><div id="grade_table"></div>';
  choose($('#split'),['Ajuste','Comprobación','Todo'],i=>{
     const values=D.grade_counts.filter(r=>i===2||r.particion===['ajuste','comprobacion'][i]);
     let rows=Object.keys(dims).map(d=>[dims[d],...['NE','0','1','2','3'].map(col=>sum(values.filter(x=>x.codigo===d).map(x=>x[col])))]);
     rows.push(['Total',...[1,2,3,4,5].map(j=>sum(rows.map(r=>r[j])))]);
     $('#grade_table').innerHTML=table(['Dimensión','NE','0','1','2','3'],rows);
  },1);
  const n=sum(D.lexical.map(x=>x.common));
  $('#lexical').innerHTML=table(['Método','Aciertos','Error absoluto medio'],[['histórico','historico'],['sintético','sintetico'],['mediana de ajuste','mediana']].map(([name,code])=>[
   code==='mediana'?'Mediana de ajuste':'Wordscores '+name,
   sum(D.lexical.map(r=>r[code+'_correct']))+' / '+n,
   decimal(sum(D.lexical.map(r=>r[code+'_mae']*r.common))/n,3)]));
}
if($('#simulation')){
  $('#simulation').innerHTML=`<div class="charttop"><strong>Prueba con dos episodios</strong><button class="reset">Restablecer</button></div>
   <div class="inputs">${['A','B'].map((e,k)=>`<section><h3>Episodio ${e}</h3>${['Respaldo numérico','Nivel 1 o superior'].map((name,j)=>`<label>${name}<output></output><input type="range" min="0" max="100" value="${j===k?95:20}" aria-label="Episodio ${e}, ${name}"></label>`).join('')}<div class="product"></div></section>`).join('')}</div>
   <label class="limit">Umbral común<output></output><input type="range" min="1" max="100" value="50"></label>
   <div id="simulation-result" aria-live="polite"></div>`;
  const sliders=all('#simulation input');
  function compute(){
    sliders.forEach(r=>r.previousElementSibling.value=decimal(+r.value/100,2));
    const [a,b,c,d,t]=sliders.map(r=>+r.value);
    const proofs=[a*b,c*d],best=Math.max(...proofs);
    const invalid=Math.max(a,c)*Math.max(b,d);
    all('.product').forEach((n,i)=>n.textContent='Producto de probabilidades · '+decimal(proofs[i]/10000,4));
    const answer=best>=100*t?'Alcanza al menos el nivel 1.':Math.max(a,c)>=t?'Solo alcanza el nivel 0 en este ejemplo.':'No hay respaldo suficiente para un nivel numérico (NE).';
    $('#simulation-result').innerHTML=`<strong>Máximo por episodio · ${decimal(best/10000,4)}</strong><p>${answer}</p><span>Al combinar los máximos de columnas se obtendría ${decimal(invalid/10000,4)}. ${invalid>best?'Ese resultado usa datos de episodios distintos.':'Ambos máximos coinciden en un mismo episodio.'}</span>`;
  }
  sliders.forEach(r=>r.oninput=compute);
  $('.reset').onclick=()=>{sliders.forEach(r=>r.value=r.defaultValue);compute();};
  compute();
}
if($('#paper')){
 $('#paper').innerHTML=`<div class="cover"><div class="mini">MANUSCRITO EN INGLÉS &nbsp; · &nbsp; 14 PÁGINAS</div>
 <h2>Extracting five Bitcoin risk signals from financial news with ten large language models</h2>
 <p>A comparative study protocol and an ordinal evidence verifier</p>
 <div class="files"><a href="llm_bitcoin.pdf" target="_blank" rel="noopener">Leer el PDF</a><a href="https://github.com/jassan-bit/LLMtextual_2026/blob/main/paper/llm_bitcoin.tex">Fuente LaTeX</a><a href="Jupyter_Book_Bitcoin.zip" download id="offline">Descargar libro ZIP</a></div></div>`;
 if(location.protocol==='file:') $('#offline').remove();
}

if($('#v3budget')){
  const sc=pages.v3_budget;
  $('#v3budget').innerHTML='<div class="mini">Proyección por límite de salida · A100 BF16</div>'+
    '<div class="seg" id="v3limit" role="group" aria-label="Tokens máximos de salida"></div>'+
    '<div class="stats" aria-live="polite" id="v3cost"></div><p id="v3limits"></p>';
  choose($('#v3limit'),sc.map(row=>fmt(row.max_new_tokens)),i=>{
    const row=sc[i], cap=Number(row.max_new_tokens);
    $('#v3cost').innerHTML=stat(row.joint_requests,'solicitudes conjuntas')+
      stat(decimal(row.full_length_minutes,2),'minutos de generación')+
      stat(decimal(row.full_length_units,2),'unidades estimadas')+
      stat(fmt(Math.floor((cap-1)/5)),'techo inicial de Mercado');
    $('#v3limits').textContent='Techos acumulados en tokens · '+
      Object.keys(dims).map((d,k)=>d+' '+fmt(Math.floor((k+1)*(cap-1)/5))).join(' · ')+'.';
  },1);
}
