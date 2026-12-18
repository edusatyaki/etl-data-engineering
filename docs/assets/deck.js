(function(){
const deck=document.getElementById('deck'),slides=[...deck.querySelectorAll('.slide')],N=slides.length;
let cur=0;
function fit(){const st=document.getElementById('stage');const s=Math.min(st.clientWidth/1280,st.clientHeight/720);deck.style.transform='scale('+s+')'}
function steps(i){return [...slides[i].querySelectorAll('.step')]}
function show(i,fromEnd){
  i=Math.max(0,Math.min(N-1,i));slides[cur].classList.remove('on');cur=i;slides[i].classList.add('on');
  steps(i).forEach(s=>s.classList.toggle('shown',!!fromEnd));
  slides[i].querySelectorAll('.opt.right-ans').forEach(o=>o.classList.toggle('right',!!fromEnd));
  document.getElementById('n').textContent=i+1;
  document.getElementById('prog').style.width=((i+1)/N*100)+'%';
  if(location.hash!=='#/'+(i+1))history.replaceState(null,'','#/'+(i+1));
}
function next(){const h=steps(cur).filter(s=>!s.classList.contains('shown'));if(h.length){h[0].classList.add('shown');if(h[0].dataset.right)slides[cur].querySelectorAll('.opt.right-ans').forEach(o=>o.classList.add('right'));return}show(cur+1)}
function prev(){const v=steps(cur).filter(s=>s.classList.contains('shown'));if(v.length){const l=v[v.length-1];l.classList.remove('shown');if(l.dataset.right)slides[cur].querySelectorAll('.opt.right-ans').forEach(o=>o.classList.remove('right'));return}if(cur>0)show(cur-1,true)}
const ov=document.getElementById('ov');
function overview(){if(ov.classList.toggle('on')){ov.innerHTML='';slides.forEach((s,i)=>{const t=document.createElement('div');t.className='th'+(i===cur?' cur':'');const c=s.cloneNode(true);c.classList.add('on');c.querySelectorAll('.step').forEach(x=>x.classList.add('shown'));t.appendChild(c);const l=document.createElement('span');l.textContent=i+1;t.appendChild(l);t.onclick=()=>{ov.classList.remove('on');show(i)};ov.appendChild(t)});ov.querySelector('.cur')?.scrollIntoView({block:'center'})}}
function fs(){if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.()}
document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;
  if(['ArrowRight','ArrowDown',' ','PageDown','Enter'].includes(e.key)){e.preventDefault();next()}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();prev()}
  else if(e.key==='Home')show(0);else if(e.key==='End')show(N-1);
  else if(e.key==='o'||e.key==='O')overview();else if(e.key==='f'||e.key==='F')fs();else if(e.key==='Escape')ov.classList.remove('on')});
deck.addEventListener('click',e=>{if(e.target.closest('button,a'))return;const r=deck.getBoundingClientRect();(e.clientX-r.left<r.width*0.25)?prev():next()});
let tx=null;document.addEventListener('touchstart',e=>tx=e.touches[0].clientX,{passive:true});
document.addEventListener('touchend',e=>{if(tx===null)return;const d=e.changedTouches[0].clientX-tx;if(Math.abs(d)>40)(d<0?next:prev)();tx=null});
document.getElementById('bp').onclick=prev;document.getElementById('bn').onclick=next;document.getElementById('bo').onclick=overview;document.getElementById('bf').onclick=fs;
document.getElementById('tot').textContent=N;
/* timers */
document.querySelectorAll('.timer').forEach(t=>{const total=+t.dataset.sec;let left=total,iv=null;const v=t.querySelector('.tv');
  const draw=()=>{v.textContent=String(Math.floor(left/60)).padStart(2,'0')+':'+String(left%60).padStart(2,'0');v.classList.toggle('done',left===0)};
  t.querySelector('.go').onclick=e=>{e.stopPropagation();if(iv){clearInterval(iv);iv=null;e.target.textContent='Start';return}e.target.textContent='Pause';iv=setInterval(()=>{if(left>0){left--;draw()}else{clearInterval(iv);iv=null}},1000)};
  t.querySelector('.rs').onclick=e=>{e.stopPropagation();clearInterval(iv);iv=null;left=total;t.querySelector('.go').textContent='Start';draw()};draw()});
window.addEventListener('resize',fit);fit();
const h=parseInt((location.hash.match(/#\/(\d+)/)||[])[1]||'1',10);show(h-1);
window.addEventListener('hashchange',()=>{const m=location.hash.match(/#\/(\d+)/);if(m&&+m[1]-1!==cur)show(+m[1]-1)});
})();
