'use strict';
(()=>{
const R=window.routeData;
const el=id=>document.getElementById(id);
const put=(id,value)=>{if(el(id))el(id).innerHTML=value};
const num=value=>value==null?'—':Number(value).toLocaleString('es-CO',{maximumFractionDigits:3});
const box=(k,v)=>'<div><small>'+text(k)+'</small><b>'+num(v)+'</b></div>';
if(el('r-buy')){
  function draw(){
    const a=el('r-ref').value, b=el('r-guess').value, mode=el('r-mode').value;
    const d=R.examples[[a,b,mode].join('|')];
    const label={hecho:'Compra ejecutada',plan:'Intención'};
    const note=mode==='none'?'Falta la compra de referencia. La precisión queda indefinida.':
      a!==b?'La predicción cambia el estado de la compra. Acertar la cantidad no compensa ese error.':
      mode==='twice'?'Una sola referencia admite un acierto. La segunda copia suma un falso positivo.':
      mode==='shared'?'La misma oración está en dos ventanas. Se conserva una ocurrencia y sus dos procedencias.':
      'El estado, la cantidad y el actor coinciden. La tupla recibe un acierto.';
    put('sentence',a==='plan'?'The company <mark>is considering buying</mark> 20 BTC.':'The company <mark>confirmed it bought</mark> 20 BTC.');
    const token=(v,miss)=>'<span class="'+(miss?'miss':'')+'">'+text(v)+'</span>';
    put('r-path','<b>Referencia · '+label[a]+'</b> → '+(mode==='none'?token('Sin extracción',true):token(label[b],a!==b))+
      (mode==='twice'?token('Copia adicional',true):mode==='shared'?token('2 ventanas · 1 hecho',false):''));
    put('r-score',[['VP',d.tp],['FP',d.fp],['FN',d.fn],['Precisión',d.precision],['Exhaustividad',d.recall],['F1',d.f1]].map(v=>box(...v)).join(''));
    el('r-note').textContent=note+' F1 = '+(2*d.tp)+' / '+(2*d.tp+d.fp+d.fn)+' = '+num(d.f1)+'.';
    el('r-guess').disabled=mode==='none';
  }
  for(const k of ['r-ref','r-guess','r-mode'])el(k).onchange=draw;
  el('r-restart').onclick=()=>{el('r-ref').value='hecho';el('r-guess').value='hecho';el('r-mode').value='twice';draw()};
  draw();
}
if(el('r-dev')){
 const name={train:'Ajuste',validation:'Validación',calibration:'Calibración',development:'Total'};
 put('r-dev',table(['Cohorte','Documentos','Oraciones','Con marcador¹','Revisiones','Historias que cruzan'],R.dev.map(x=>[name[x.stage],...['docs','sentences','neg_sentences','revisions','crossing'].map(k=>num(x[k]))])));
}
if(el('r-cases')){
 const line=(label,b)=>'<p><strong>'+label+'</strong> '+text(String(b))+'</p>';
 put('r-cases',R.cases.map((x,i)=>'<details><summary>'+String(i+1).padStart(2,'0')+' · '+text(x.criterio)+' <small>('+text(x.id.replaceAll('_',' '))+')</small></summary>'+line('Entrada',x.entrada)+line('Referencia',x.referencia)+line('Predicción',x.prediccion)+line('Esperado',JSON.stringify(x.esperado))+line('Obtenido',JSON.stringify(x.obtenido))+'</details>').join(''));
}
if(el('rcheck')){
 function refresh(){
 const selected=el('evid-filter').value;
 const rows=R.matrix.filter(x=>!selected||x.Estado===selected);
 el('r-amount').textContent=rows.length+' de '+R.matrix.length+' requisitos';
 put('rcheck',table(['Guía','Aplicación','Evidencia','Estado y pendiente'],rows.map(x=>[
 'Pág. '+text(x['Página'])+'<br>'+text(x.Ruta),'<b>'+text(x.Requisito)+'</b><br>'+text(x['Aplicación al proyecto']),
 '<a href="https://github.com/jassan-bit/LLMtextual_2026/blob/main/'+text(x['Archivo o enlace'])+'">'+text(x.Evidencia)+'</a>',
 '<b>'+text(x.Estado)+'</b><br>'+text(x.Pendiente)])));
 }
 el('evid-filter').onchange=refresh;refresh();
}
})();
