'use strict';
(() => {
  const e = document.querySelector.bind(document);
  const active=e('.group a[aria-current]');
  if(active && active.offsetTop > e('#side').clientHeight-100) e('#side').scrollTop=active.offsetTop-230;
  if(e('#guide-index')){
    e('#guide-index').innerHTML=pages.search.slice(8,22).map(([k,name],i)=>
      '<a href="'+k+'.html"><span>'+String(i+1).padStart(2,'0')+'</span>'+text(name)+'</a>').join('');
  }
  if(e('#model-notes')){
    const notes=[
      '28 capas, 12 cabezas Q y 2 KV. RoPE y RMSNorm.','Decodificador autorregresivo de texto con GQA. Referencia compacta de la serie 3.2.',
      'Gemma 2 adaptado a instrucciones, de entrada y salida textual. Variante compacta de la familia.',
      '28 capas, 28 cabezas Q y 4 KV. El límite publicado ampliado exige configurar el contexto.',
      '36 capas, 32 cabezas Q y 8 KV. La proyección de consulta de 32 × 128 difiere del ancho residual de 2.560.',
      'Llama 3.1 de texto con atención agrupada. Difiere de B2 en tamaño y generación de entrenamiento.',
      'Configuración de 32 capas, ancho 4.096, 32 cabezas Q y 8 KV. Registrar el tokenizador de v0.3.',
      'Gemma 2 de texto, variante de 9B para instrucciones. Contraste dentro de la familia de B3.',
      'La variante Gemma 3 de 4B admite imagen y texto. Se usa exclusivamente la entrada textual.',
      'Phi-3.5 mini es un decodificador denso de 3,8 mil millones de parámetros. Verificar longitud efectiva.',
      'Phi-4 mini cambia vocabulario y posentrenamiento. Utilizar su propia plantilla de conversación.',
      'La base OLMo 2 de 7B documenta 32 capas y ancho 4.096. Se propone la variante Instruct de noviembre de 2024.',
      'Granite 3.3 de 8B sigue instrucciones y publica un contexto de 128K. El protocolo restringe el texto al tramo común.'
    ];
    e('#model-notes').innerHTML=table(['ID','Ficha técnica','Distinción útil para el experimento'],pages.models.map((r,i)=>[
      r.id,'<a href="'+text(r.model_card)+'">'+text(r.model_id)+'</a>',notes[['B1','B2','B3','M1','M2','M3','M4','M5','M6','M7','M8','M9','M10'].indexOf(r.id)]]));
  }
  if(e('#attention-lab')){
    const lab=e('#attention-lab');
    lab.innerHTML='<label>Producto de «fell» consigo mismo antes de dividir por √2 · <output></output><input type="range" min="-3" max="5" step="0.1" value="2"></label><div class="weights"><span></span><span></span></div><p aria-live="polite"></p><button class="restart">Restablecer</button>';
    const slider=lab.querySelector('input');
    function update(){
      const z=+slider.value, w=1/(1+Math.exp((1-z)/Math.sqrt(2)));
      lab.querySelector('output').value=decimal(z);
      lab.querySelector('.weights span').style.width=100*(1-w)+'%';
      lab.querySelector('p').textContent='Peso de BTC = '+decimal(1-w,4)+' · Peso de fell = '+decimal(w,4)+'. La segunda fila de AV es [1, '+w.toFixed(4)+']. Se mantiene fijo el primer producto en 1.';
    }
    slider.oninput=update;
    lab.querySelector('button').onclick=()=>{slider.value=2;update()};
    update();
  }
  if(e('#score-lab')){
    const lab=e('#score-lab');
    lab.innerHTML='<div class="inputs">'+['NE correctos de 8 ·','Grados con respaldo de 2 ·'].map((s,i)=>'<label>'+s+' <output></output><input type="range" min="0" max="'+[8,2][i]+'" value="'+[6,1][i]+'"></label>').join('')+'</div><strong aria-live="polite"></strong>';
    const sliders=[...lab.querySelectorAll('input')];
    function change(){
      const [x,y]=sliders.map(s=>+s.value);
      sliders.forEach(s=>s.previousElementSibling.value=s.value);
      lab.querySelector('strong').textContent='Puntuación de la dimensión = '+decimal((x/8+y/2)/2,4)+'  ·  Aciertos válidos con los requisitos de cada estrato = '+(x+y)+' de 10';
    }
    sliders.forEach(s=>s.oninput=change); change();
  }
  if(e('#quiz')){
    const lab=e('#quiz'), cases=pages.cases;
    let i=0, seen=new Map();
    function show(){
      const c=cases[i], d=c.señal;
      lab.innerHTML='<div class="charttop"><strong>Decisión '+(i+1)+' de '+cases.length+'</strong><label>Ir al caso <select id="jump" aria-label="Caso de práctica">'+cases.map((a,j)=>'<option value="'+j+'" '+(i===j?'selected':'')+'>'+a.id+' · '+dims[a.señal]+'</option>').join('')+'</select></label></div>'+
        '<blockquote lang="en">'+text(c.texto)+'</blockquote><p>¿Qué grado asignas a <strong>'+dims[d]+' ('+d+')</strong>?</p>'+
        '<div class="grades">'+['NE','0','1','2','3'].map(g=>'<button type="button">'+g+'</button>').join('')+'</div>'+
        '<div class="feedback" aria-live="polite"></div><div class="charttop"><button class="prev" '+(!i?'disabled':'')+'>← Anterior</button><span class="status"></span><button class="forward">'+(i===cases.length-1?'Volver al inicio':'Siguiente →')+'</button></div>';
      function progress(){lab.querySelector('.status').textContent='Resueltos · '+seen.size+' / 26 · Aciertos al primer intento · '+[...seen.values()].filter(Boolean).length;}
      progress();
      e('#jump').onchange=()=>{i=+e('#jump').value;show()};
      lab.querySelector('.prev').onclick=()=>{if(i)i--;show()};
      lab.querySelector('.forward').onclick=()=>{i=(i+1)%cases.length;show()};
      lab.querySelectorAll('.grades button').forEach(b=>b.onclick=()=>{
        const correct=b.textContent===c.grado;
        if(!seen.has(i))seen.set(i,correct);
        lab.querySelectorAll('.grades button').forEach(g=>g.setAttribute('aria-pressed',String(g===b)));
        lab.querySelector('.feedback').innerHTML='<strong>'+(correct?'Correcto':'Revisa el criterio')+' · '+d+' '+c.grado+'</strong><p>'+text(c.entidad)+' · '+text(c.evento)+'</p><p><b>S001 · '+(c.grado==='NE'?'Contexto':'Evidencia')+'</b> «'+text(c.evidencia)+'»</p><p>'+text(c.justificación)+'</p><p><b>Error posible</b> · '+text(c.error)+'</p>';
        progress();
      });
    }
    show();
  }
  if(e('#prompt-view')){
    e('#prompt-view').innerHTML='<pre lang="en">'+text(pages.instruction)+'</pre>';
    e('#response-view').innerHTML='<pre lang="en">'+text(JSON.stringify(pages.source,null,2))+'</pre><details class="sample"><summary>Ver las cinco decisiones en JSON</summary><pre>'+text(JSON.stringify(pages.response,null,2))+'</pre></details>';
  }
  if(e('#keyword')){
    const items=all('.bib');
    function filter(){
      const q=clean(e('#keyword').value); let n=0;
      items.forEach(el=>{el.hidden=!clean(el.textContent).includes(q);if(!el.hidden)n++});
      e('#count').textContent=n+' de '+items.length+' referencias';
    }
    function openRef(){
      if(/^#ref-\d+$/.test(location.hash)){
        e('#keyword').value='';filter();
        const ref=e(location.hash);
        if(ref){ref.querySelector('details').open=true;ref.scrollIntoView({block:'start'});}
      }
    }
    e('#keyword').oninput=filter; filter(); openRef(); window.addEventListener('hashchange',openRef);
  }
  all('.diagram img').forEach(img=>{
    const link=document.createElement('a');link.href=img.getAttribute('src');link.target='_blank';
    link.rel='noopener';link.title='Abrir el diagrama vectorial';img.replaceWith(link);link.append(img);
  });
})();

