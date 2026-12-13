'use strict';
(()=>{
const d=window.inferenceData, q=id=>document.getElementById('i-'+id);
const num=(n,k=3)=>Number(n).toFixed(k).replace('.',','), pc=x=>num(100*x,1)+' %';
const label=(name,field)=>`<label>${name}${field}</label>`;
const opts=(id,list,v)=>`<select id="i-${id}">${list.map(([key,title])=>`<option value="${key}" ${key==v?'selected':''}>${title}</option>`).join('')}</select>`;
const stats=items=>`<div class="i-numbers">${items.map(([v,l])=>`<span><strong>${v}</strong>${l}</span>`).join('')}</div>`;
const ninput=(id,v,step,min,max)=>`<input id="i-${id}" type="number" value="${v}" step="${step}" min="${min}" max="${max}">`;
const svg=(name,h,body)=>`<div class="i-chart"><svg viewBox="0 0 660 ${h}" role="img" aria-label="${name}">${body}</svg></div>`;
const line=(x,y,x2,y2,color='var(--line)',width=1,style='')=>`<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}" ${style}/>`;
const txt=(x,y,msg,align='middle')=>`<text x="${x}" y="${y}" text-anchor="${align}">${msg}</text>`;
const dot=(x,y,color='var(--navy)')=>`<circle cx="${x}" cy="${y}" r="5" fill="${color}" stroke="var(--bg)" stroke-width="1.5"/>`;
if(q('size')){
 const el=q('size');
 el.innerHTML=`<b>Ejercicio normal · sin datos de noticias</b><div class="i-fields">${label('Desviación supuesta',ninput('sd',.15,'any',.0001,10))}${label('Margen útil',ninput('delta',.03,'any',.0001,1))}${label('Pares disponibles',ninput('pairs',100,1,1,10000000))}${label('Potencia objetivo',opts('target',[[.8,'80 %'],[.9,'90 %'],[.95,'95 %']],.8))}${label('Nivel bilateral',opts('alpha',[[1,'0,05 · un par'],[3,'0,05/3 · tres pares']],3))}</div><div id="i-result" aria-live="polite"></div><button type="button" id="i-reset">Restaurar ejemplo</button>`;
 function calculate(){
 const sd=+q('sd').value,delta=+q('delta').value,n=+q('pairs').value;
 if([...el.querySelectorAll('input')].some(e=>!e.value||!e.validity.valid)||!Number.isInteger(n)) {q('result').textContent='Usa números positivos dentro de los límites y una cantidad entera de pares.';return;}
 const za=+q('alpha').value===1?1.959963984540054:2.39397979981851;
 const zp={'0.8':.8416212335729143,'0.9':1.2815515655446004,'0.95':1.6448536269514722}[q('target').value];
 const c=sd*(za+zp),raw=(c/delta)**2;
 q('result').innerHTML=stats([[fmt(Math.ceil(raw)),'pares requeridos'],[num(c/Math.sqrt(n),6),'DMD con '+fmt(n)+' pares']])+`Cuantiles ${num(za,5)} y ${num(zp,5)} · Tamaño sin redondear ${num(raw,3)}. ${n>=Math.ceil(raw)?'El tamaño alcanza el objetivo aproximado.':'El tamaño disponible queda por debajo del objetivo.'}`;
 }
 el.oninput=calculate;el.onchange=calculate;q('reset').onclick=()=>{for(const [k,v] of Object.entries({sd:.15,delta:.03,pairs:100,target:.8,alpha:3}))q(k).value=v;calculate()};calculate();
}
if(q('power')){
 const el=q('power'),measures=[['AB','A−B'],['AC','A−C'],['BC','B−C'],['any','Al menos uno'],['all','Los tres']];
 el.innerHTML=`<b>Simulación · tres perfiles ficticios</b><div class="i-fields">${label('Entorno y bloque',opts('block',[[1,'Independiente'],[4,'Temporal · 4'],[2,'Temporal · 2'],[8,'Temporal · 8']],1))}${label('Efecto adyacente',opts('d',[[0,'Nula global'],[.01,'0,01'],[.02,'0,02'],[.03,'0,03'],[.05,'0,05']],.02))}${label('Rechazo tras Holm',opts('which',measures,'AB'))}</div><div id="i-plot"></div>`;
 function plot(){
 const b=+q('block').value;
 for(const opt of q('d').options)opt.disabled=b>1&&![0,.02].includes(+opt.value);
 if(q('d').selectedOptions[0].disabled)q('d').value=.02;
 const delta=+q('d').value,k=q('which').value,series=d.power.filter(r=>r.block===b&&r.d===delta).sort((a,b)=>a.n-b.n);
 const x=i=>68+550*i/(series.length-1),y=v=>244-214*v,ref=delta?.8:.05;
 const title=delta?'Potencia ajustada':'Rechazo bajo la nula'+(k==='any'?' · error familiar':'');
 let fig=[0,.25,.5,.75,1].map(t=>line(54,y(t),638,y(t))+txt(46,y(t)+5,Math.round(t*100)+' %','end')).join('');
 fig+=line(54,y(ref),638,y(ref),'var(--teal)',1.7,'stroke-dasharray="6 4"')+txt(637,y(ref)-7,pc(ref),'end');
 series.forEach((r,i)=>{
 const X=x(i),a=y(r[k+'_lo']),h=y(r[k+'_hi']);
 if(i&&r.n<=300&&b===1)fig+=line(x(i-1),y(series[i-1][k]),X,y(r[k]),'var(--navy)',1.6);
 if(i&&series[i-1].n>=1000)fig+=line(x(i-1),y(series[i-1][k]),X,y(r[k]),'var(--navy)',1.6);
 fig+=line(X,h,X,a,'var(--navy)',2)+line(X-5,h,X+5,h,'var(--navy)',2)+line(X-5,a,X+5,a,'var(--navy)',2)+dot(X,y(r[k]))+txt(X,268,r.n);
 });
 fig+=txt(340,298,'Familias por ensayo · tamaños simulados');
 const best=series.find(r=>r[k]>=.8);
 q('plot').innerHTML=`<strong>${title} · ${q('which').selectedOptions[0].text}</strong>`+
 svg(title,310,fig)+`<small>Intervalos de Monte Carlo del 95 %. El eje horizontal muestra categorías igualmente espaciadas. Las líneas guían la lectura entre tamaños probados. Verde indica ${delta?'la meta del 80 %':'el nivel familiar del 5 %'}.</small><p aria-live="polite">${delta?(best?'Primer punto sobre la meta, '+fmt(best.n)+' familias ('+pc(best[k])+').':'Ningún punto de esta serie alcanzó el 80 %.'):(k==='any'?'La frecuencia de al menos un falso positivo estima el error familiar.':'Selecciona «Al menos uno» para ver el error familiar.')}</p>`+
 table(['Familias','Evaluables','Rechazo','IC 95 % MC','Condicional'],series.map(r=>[r.n,r.supported+'/500',pc(r[k]),pc(r[k+'_lo'])+' – '+pc(r[k+'_hi']),r[k+'_conditional']==null?'NEst':pc(r[k+'_conditional'])]));
 }
 el.onchange=plot;plot();
}
if(q('family')){
 const el=q('family');let t=0;
 el.innerHTML=`<b>Ejercicio artificial · 16 familias</b><div class="i-fields">${label('Familias por bloque',opts('fb',[[1,'1 · independiente'],[4,'4 · principal temporal'],[2,'2 · sensibilidad'],[8,'8 · sensibilidad']],1))}</div><div id="i-draw" aria-live="polite"></div><button type="button" id="i-next">Siguiente remuestra</button>`;
 function sample(){
 const ids=d.samples[q('fb').value][t],a=ids.filter(i=>i%4===0).length/16,c=ids.filter(i=>i%2===0).length/16;
 q('draw').innerHTML=`Remuestra ${t+1} de las primeras 32 · semilla 1701<div class="i-chips">${ids.map((i,j)=>`<span class="${ids.indexOf(i)<j?'irep':''}">F${String(i).padStart(2,'0')}<small>2 versiones</small></span>`).join('')}</div>`+
 `Se eligieron ${new Set(ids).size} familias distintas. Las copias repetidas aparecen en verde. Entran las mismas 32 versiones con multiplicidad en los tres perfiles.`+
 table(['Métrica','A','B','C'],[['S',num(.5+.5*a),'0,900',num(.5+.5*c)],['Micro-F1','1,000','0,889',num(2*c/(1+c))]]);
 }
 q('fb').onchange=()=>{t=0;sample()};q('next').onclick=()=>{t=(t+1)%32;sample()};sample();
}
if(q('interval')){
 const el=q('interval');
 const intervals=[['Diferencia pequeña',.009,.003,.015,'95 %'],['Supera δ en el punto',.025,.006,.044,'95 %'],['Por encima de δ',.036,.024,.048,'95 %'],['TOST de un solo par',.0015,-.009,.012,'90 %'],['Inconcluso',-.002,-.040,.036,'95 %']];
 el.innerHTML=`<b>Intervalos ilustrativos · efectos inventados</b><div class="i-fields">${label('Margen de referencia',opts('mar',[[.01,'0,01'],[.02,'0,02'],[.03,'0,03'],[.05,'0,05']],.02))}</div><div id="i-band"></div>`;
 function band(){
 const r=+q('mar').value,x=t=>410+3850*t;
 let fig=`<rect x="${x(-r)}" y="32" width="${7700*r}" height="229" fill="var(--tint)"/>`;
 for(const k of [-r,0,r])fig+=line(x(k),32,x(k),261,k?'var(--teal)':'var(--sub)',1.5,'stroke-dasharray="5 4"')+txt(x(k),21,k===0?'0':k<0?'−δ':'+δ');
 const rows=[];
 intervals.forEach(([name,v,a,b,level],i)=>{
  const y=54+i*46;
  fig+=txt(4,y+5,(i===3?'TOST':'Caso '+(i+1))+' · IC '+level,'start')+line(x(a),y,x(b),y,'var(--navy)',3)+line(x(a),y-6,x(a),y+6,'var(--navy)',2)+line(x(b),y-6,x(b),y+6,'var(--navy)',2)+dot(x(v),y);
  rows.push([i+1,num(v,4),'['+num(a)+', '+num(b)+']',i===3?(a>-r&&b<r?'Dentro de los límites de TOST':'Equivalencia sin demostrar'):a>r?'Todo el IC supera δ':a<=0&&b>=0?'Compatible con cero':v>r?'El punto supera δ, el IC lo cruza':'Positivo con punto bajo el margen']);
 });
 for(let k=-5;k<=5;k+=2)fig+=txt(x(k/100),285,num(k/100,2));
 q('band').innerHTML=svg('Diferencias ilustrativas e intervalos frente a cero y los márgenes',307,fig)+table(['Caso','Punto','Intervalo','Lectura geométrica'],rows);
 }
 q('mar').onchange=band;band();
}
const gh='https://github.com/jassan-bit/LLMtextual_2026/blob/main/';
if(q('zip'))q('zip').innerHTML=location.protocol==='file:'?'Copia local extraída':'<a href="Jupyter_Book_Bitcoin.zip" download>Libro sin conexión</a>';
function matrix(kind,records,root){
 root.classList.add('i-grid');
 const keys=Object.keys(d[kind][0]).filter(k=>k!=='Archivo');
 root.innerHTML=records.length?table(keys,records.map(r=>keys.map(k=>k==='Evidencia'?`<a href="${gh+r.Archivo}">${text(r[k])}</a>`:text(r[k])))):'Ningún registro.';
}
for(const k of ['products','pages','rubric'])if(q(k))matrix(k,d[k],q(k));
if(q('score')){
 let cats=[...new Set(d.rubric.map(r=>r['Categoría']))];
 const add=(rows,k)=>rows.reduce((s,r)=>s+Number(r[k]),0);
 q('score').innerHTML=`<b>Autoevaluación provisional · ${add(d.rubric,'Puntos')} de 100</b>`+cats.map(name=>{
 const rows=d.rubric.filter(r=>r['Categoría']===name),v=add(rows,'Puntos'),max=add(rows,'Máximo');
 return `<div class="i-row"><strong>${name}</strong><span>${v} / ${max}</span></div><div class="i-track"><div style="width:${100*v/max}%"></div></div>`;
 }).join('');
 q('controls').innerHTML=label('Estado',opts('status',['Todos','Cumple','Parcial','Pendiente'].map(s=>[s,s]),'Todos'))+'<p id="i-num" aria-live="polite"></p><div id="i-check"></div>';
 function filter(){
 const rows=d.controls.filter(r=>q('status').value==='Todos'||r.Estado===q('status').value);
 q('num').textContent=rows.length+' de 10 controles';matrix('controls',rows,q('check'));
 }
 q('status').onchange=filter;filter();
}
if(q('refs')){
 q('refs').innerHTML=d.references.map(r=>`<section class="i-ref"><strong>${r['Guía']}. ${text(r['Autoría'])} (${r['Año']})</strong><p><a href="${r.URL}">${text(r['Título'])}</a></p><small>${text(r['Edición'])}${r.DOI?' · DOI '+text(r.DOI):''}${r.Ficha?` · <a href="e1-${+r.Ficha<=38?'14':'33'}.html#ref-${r.Ficha}">Ficha ${r.Ficha}</a>`:''}</small><p>${text(r['Uso y límite'])}</p></section>`).join('');
}
})();
