/* Clickable anatomy questions for Study Hub quizzes. */
(function(){
 if(!window.NGN) return;
 const regions=[
  {name:'Frontal bone',d:'M286 63 Q342 66 370 119 L381 149 334 153 302 138 280 112Z'},
  {name:'Parietal bone',d:'M97 119 Q120 52 224 43 L243 49 260 111 241 148 211 148 169 174 119 180 78 158Z'},
  {name:'Temporal bone at the pterion',d:'M160 211 Q181 177 218 158 L248 160 273 132 286 134 300 159 301 195 278 220 245 238 228 249 203 223Z'},
  {name:'Occipital bone',d:'M63 172 Q78 195 113 213 L151 232 177 259 Q113 259 88 234 Q69 212 63 172Z'}
 ];
 function hotspot(card,q,locked){
  let selected=locked?locked.pick:null, done=!!locked;
  card.innerHTML='<p class="qtext">'+q.q+'</p><p>Tap the skull region you would select. You can change your selection before checking.</p>'+
   '<div class="hswrap" style="position:relative;max-width:500px;margin:auto;background:#f9f0df;border-radius:12px;overflow:hidden">'+
   '<img src="assets/study-reviews/skull-lateral.svg" alt="Lateral skull facing right. Select a region on the drawing." style="display:block;width:100%;height:auto">'+
   '<svg viewBox="0 0 500 400" aria-label="Selectable skull regions" style="position:absolute;inset:0;width:100%;height:100%"></svg></div>'+
   '<p class="hstatus" aria-live="polite">No region selected.</p><button type="button" class="check" id="chk" disabled>Check</button>'+
   '<span class="verdict" id="vd"></span><div class="rat" id="rat"><b>Why:</b> '+q.why+'</div>';
  const svg=card.querySelector('svg'), status=card.querySelector('.hstatus'), chk=card.querySelector('#chk');
  const nodes=regions.map((r,i)=>{
    const el=document.createElementNS('http://www.w3.org/2000/svg','path');
    el.setAttribute('d',r.d);el.setAttribute('tabindex','0');el.setAttribute('role','button');
    el.setAttribute('aria-label','Skull region '+(i+1));el.setAttribute('stroke','transparent');
    el.style.cursor='pointer';svg.appendChild(el);
    function choose(){if(done)return;selected=i;paint();chk.disabled=false;status.textContent='Region '+(i+1)+' selected.';}
    el.addEventListener('click',choose);
    el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose();}});
    return el;
  });
  function paint(){nodes.forEach((el,i)=>{
   let correct=done&&i===2, wrong=done&&selected===i&&i!==2;
   el.setAttribute('fill',correct?'rgba(16,170,92,.42)':wrong?'rgba(230,54,77,.42)':selected===i?'rgba(49,123,255,.4)':'transparent');
   el.setAttribute('stroke',correct?'#16814d':wrong?'#bf263a':selected===i?'#317bff':'transparent');
   el.setAttribute('stroke-width','3');el.setAttribute('aria-pressed',String(selected===i));
  });}
  function grade(){done=true;paint();chk.disabled=true;status.textContent=(selected===2?'Correct. ':'Not quite. ' )+'The highlighted correct region is the temporal bone near the pterion.';return selected===2;}
  if(locked)grade();else paint();
  return {grade:grade,state:()=>({pick:selected}),ready:()=>selected!==null};
 }
 if(typeof NGN.add==='function') NGN.add('hotspot',hotspot,'Click the skull');
 else {
  const oldHandles=NGN.handles, oldRender=NGN.render;
  NGN.handles=t=>t==='hotspot'||oldHandles(t);
  NGN.render=(card,q,locked)=>q.type==='hotspot'?hotspot(card,q,locked):oldRender(card,q,locked);
  NGN.label.hotspot='Click the skull';
 }
})();
