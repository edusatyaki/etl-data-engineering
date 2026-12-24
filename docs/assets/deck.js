(function(){
const deck=document.getElementById('deck'),slides=[...deck.querySelectorAll('.slide')],N=slides.length;
const P=slides.map(s=>+s.dataset.p),T=P[N-1],at=p=>Math.max(0,P.indexOf(Math.min(p,T)));
let cur=0;
function fit(){const st=document.getElementById('stage');const s=Math.min(st.clientWidth/1280,st.clientHeight/720);deck.style.transform='scale('+s+')'}
function steps(i){return [...slides[i].querySelectorAll('.step')]}
function show(i,fromEnd){
  i=Math.max(0,Math.min(N-1,i));slides[cur].classList.remove('on');cur=i;slides[i].classList.add('on');
  steps(i).forEach(s=>s.classList.toggle('shown',!!fromEnd));
  slides[i].querySelectorAll('.opt.right-ans').forEach(o=>o.classList.toggle('right',!!fromEnd));
  document.getElementById('n').textContent=P[i];
  document.getElementById('prog').style.width=(P[i]/T*100)+'%';
  if(location.hash!=='#/'+P[i])history.replaceState(null,'','#/'+P[i]);
  quiz(slides[i]);
}
/* timed MCQ: counts down, then moves to the answer slide */
const picks={};let qiv=null;
function quiz(s){
  clearInterval(qiv);qiv=null;
  if(s.classList.contains('mcqans')){const p=picks[cur-1],r=s.querySelector('.opt.right').dataset.l;
    s.querySelectorAll('.opt').forEach(o=>o.classList.toggle('mine',o.dataset.l===p));
    s.querySelector('.verdict').textContent=!p?'The correct answer':p===r?'Correct, well done!':'Not this time. You chose '+p;return}
  if(!s.classList.contains('mcq'))return;
  const c=s.querySelector('.count'),b=c.querySelector('b'),run=c.querySelector('.run'),pb=s.querySelector('.mp');
  let total=+c.dataset.sec,end=0,left=total*1000,on=true;delete picks[cur];
  s.querySelectorAll('.opt').forEach(o=>{o.classList.remove('mine');
    const pick=e=>{e.stopPropagation();picks[cur]=o.dataset.l;s.querySelectorAll('.opt').forEach(x=>x.classList.toggle('mine',x===o))};
    o.onclick=pick;o.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pick(e)}}});
  const draw=()=>{b.textContent=Math.ceil(left/1000);run.style.strokeDashoffset=100-100*left/(total*1000);c.classList.toggle('low',left<=3000)};
  const go=()=>{end=Date.now()+left;clearInterval(qiv);qiv=setInterval(()=>{left=Math.max(0,end-Date.now());draw();if(left<=0){clearInterval(qiv);qiv=null;if(ov.classList.contains('on'))return;show(cur+1)}},100)};
  const toggle=()=>{on=!on;pb.textContent=on?'Pause':'Resume';if(on)go();else{clearInterval(qiv);qiv=null}};
  pb.textContent='Pause';pb.onclick=e=>{e.stopPropagation();toggle();pb.blur()};s.toggle=toggle;
  s.querySelector('.ma').onclick=e=>{e.stopPropagation();left+=10000;total+=10;end+=10000;draw();e.currentTarget.blur()};
  s.querySelector('.ms').onclick=e=>{e.stopPropagation();show(cur+1)};
  s.pick=l=>s.querySelector('.opt[data-l="'+l+'"]')?.click();
  draw();go();
}
function next(){const h=steps(cur).filter(s=>!s.classList.contains('shown'));if(h.length){h[0].classList.add('shown');if(h[0].dataset.right)slides[cur].querySelectorAll('.opt.right-ans').forEach(o=>o.classList.add('right'));return}show(cur+1)}
function prev(){const v=steps(cur).filter(s=>s.classList.contains('shown'));if(v.length){const l=v[v.length-1];l.classList.remove('shown');if(l.dataset.right)slides[cur].querySelectorAll('.opt.right-ans').forEach(o=>o.classList.remove('right'));return}if(cur>0)show(cur-1,true)}
const ov=document.getElementById('ov');
function overview(){if(ov.classList.toggle('on')){ov.innerHTML='';slides.forEach((s,i)=>{if(s.classList.contains('mcqans'))return;const t=document.createElement('div');t.className='th'+(P[i]===P[cur]?' cur':'');const c=s.cloneNode(true);c.classList.add('on');c.querySelectorAll('.step').forEach(x=>x.classList.add('shown'));t.appendChild(c);const l=document.createElement('span');l.textContent=P[i];t.appendChild(l);t.onclick=()=>{ov.classList.remove('on');show(i)};ov.appendChild(t)});ov.querySelector('.cur')?.scrollIntoView({block:'center'})}}
function fs(){if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.()}
/* tool screens open at full size */
const zm=document.createElement('div');zm.id='zoom';document.body.append(zm);
const unzoom=()=>{const w=zm.classList.contains('on');zm.classList.remove('on');zm.innerHTML='';return w};
zm.onclick=unzoom;
document.querySelectorAll('.shot').forEach(b=>b.onclick=e=>{e.stopPropagation();const i=b.querySelector('img').cloneNode();zm.append(i);zm.classList.add('on');b.blur()});
document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(unzoom()){e.preventDefault();return}
  if(['ArrowRight','ArrowDown',' ','PageDown','Enter'].includes(e.key)){e.preventDefault();next()}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();prev()}
  else if(slides[cur].classList.contains('mcq')&&/^[a-dA-D1-4]$/.test(e.key))slides[cur].pick(/\d/.test(e.key)?'ABCD'[e.key-1]:e.key.toUpperCase());
  else if((e.key==='p'||e.key==='P')&&slides[cur].classList.contains('mcq'))slides[cur].toggle();
  else if(e.key==='Home')show(0);else if(e.key==='End')show(N-1);
  else if(e.key==='o'||e.key==='O')overview();else if(e.key==='f'||e.key==='F')fs();else if(e.key==='Escape')ov.classList.remove('on')});
deck.addEventListener('click',e=>{if(e.target.closest('button,a,.slide.mcq'))return;const r=deck.getBoundingClientRect();(e.clientX-r.left<r.width*0.25)?prev():next()});
let tx=null;document.addEventListener('touchstart',e=>tx=e.touches[0].clientX,{passive:true});
document.addEventListener('touchend',e=>{if(tx===null)return;const d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>40)(d<0?next:prev)();tx=null});
document.getElementById('bp').onclick=prev;document.getElementById('bn').onclick=next;document.getElementById('bo').onclick=overview;document.getElementById('bf').onclick=fs;
document.getElementById('tot').textContent=T;
/* timers */
document.querySelectorAll('.timer').forEach(t=>{const total=+t.dataset.sec;let left=total,iv=null;const v=t.querySelector('.tv');
  const draw=()=>{v.textContent=String(Math.floor(left/60)).padStart(2,'0')+':'+String(left%60).padStart(2,'0');v.classList.toggle('done',left===0)};
  t.querySelector('.go').onclick=e=>{e.stopPropagation();if(iv){clearInterval(iv);iv=null;e.target.textContent='Start';return}e.target.textContent='Pause';iv=setInterval(()=>{if(left>0){left--;draw()}else{clearInterval(iv);iv=null}},1000)};
  t.querySelector('.rs').onclick=e=>{e.stopPropagation();clearInterval(iv);iv=null;left=total;t.querySelector('.go').textContent='Start';draw()};draw()});
/* long code lines: shrink a little, then wrap, so nothing is cut off on a projector */
function fitCode(){slides.forEach(s=>{const on=s.classList.contains('on');s.classList.add('on');
  s.querySelectorAll('pre').forEach(p=>{let f=parseFloat(getComputedStyle(p).fontSize);const min=f*.8;
    while(p.scrollWidth>p.clientWidth+1&&f>min){f-=.5;p.style.fontSize=f+'px'}
    if(p.scrollWidth>p.clientWidth+1){p.style.whiteSpace='pre-wrap';p.style.overflowWrap='anywhere'}});
  if(!on)s.classList.remove('on')})}
(document.fonts?.ready||Promise.resolve()).then(fitCode);
window.addEventListener('resize',fit);fit();
const h=parseInt((location.hash.match(/#\/(\d+)/)||[])[1]||'1',10);show(at(h));
window.addEventListener('hashchange',()=>{const m=location.hash.match(/#\/(\d+)/);if(m&&+m[1]!==P[cur])show(at(+m[1]))});
})();
