'use strict';
// All cells are aggregate counts. Changes are local to the browser.
(function(){
  const el=document.querySelector('#diagnostic31');
  if (!el || !window.v31Matrices) return;
  const fields=[
    ['Modelo', [['B1','Qwen'],['B2','Llama'],['B3','Gemma']]],
    ['Versión', [['V2','V2'],['V3.1','V3.1']]],
    ['Lectura', [['A','A'],['B','B (humano–IA)']]],
    ['Dimensión', [['all','Conjunto'],['M','Mercado'],['C','Crédito'],['L','Liquidez'],['R','Regulación'],['U','Incertidumbre']]]
  ];
  const state=['B3','V3.1','A','all'];
  const labels=['NE','0','1','2','3'];
  const pct=(n,d)=>d?(100*n/d).toFixed(1).replace('.',',')+' %':'Sin base';
  const total=row=>row.reduce((a,b)=>a+b,0);
  const controls=el.appendChild(document.createElement('div'));
  controls.className='controls31';
  const view=el.appendChild(document.createElement('div'));
  view.setAttribute('aria-live','polite');
  function render(){
    const [m,v,r,d]=state;
    const a=window.v31Matrices[m][v][r][d];
    const n=total(a.map(total)), invalid=total(a.map(row=>row[5]));
    const h=total(a.map((row,i)=>row[i]));
    const z=total(a.map(row=>row[1])),ne=total(a[0]);
    const correctNE=a[0][0];
    const numericHits=h-correctNE;
    view.innerHTML='<div class="stats">'+stat((n-invalid)+'/'+n,'válidas')+
      stat(pct(h,n),'aciertos / total')+stat(pct(h,n-invalid),'aciertos / válidas')+
      stat(numericHits,'grados numéricos exactos')+'</div>'+
      table(['Referencia ↓','NE','0','1','2','3','Inválida','Total'],a.map((row,i)=>[labels[i],...row,total(row)]))+
      '<p>El modelo emitió <b>'+z+'</b> ceros. La lectura marcaba NE en <b>'+a[0][1]+
      '</b> de esos casos ('+pct(a[0][1],z)+'). Entre las '+ne+' referencias NE, la proporción de ceros fue <b>'+
      pct(a[0][1],ne)+'</b>. Las coincidencias en NE fueron '+correctNE+'.</p>';
    view.querySelectorAll('tbody tr').forEach((row,i)=>{
      row.children[i+1].classList.add('hit31');
      row.children[6].classList.add('invalid31');
      if (i===0) row.children[2].classList.add('false31');
    });
  }
  fields.forEach(([lab,opts],i)=>{
    const tag=controls.appendChild(document.createElement('label'));
    tag.textContent=lab;
    const selector=tag.appendChild(document.createElement('select'));
    opts.forEach(([k,x])=>selector.add(new Option(x,k)));
    selector.value=state[i];
    selector.addEventListener('change',()=>{ state[i]=selector.value;render(); });
  });
  render();
})();
