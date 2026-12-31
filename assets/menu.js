const button=document.querySelector('#menu');
const nav=document.querySelector('#enlaces');
function show(on){
 button.setAttribute('aria-expanded',String(on));
 button.textContent=on?'Cerrar':'Menú';
 nav.classList.toggle('open',on);
}
button.addEventListener('click',()=>show(!nav.classList.contains('open')));
nav.addEventListener('click',()=>show(false));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){show(false);button.focus()}});
document.addEventListener('focusin',e=>{if(!e.target.closest('.bar'))show(false)});
document.addEventListener('click',e=>{if(!e.target.closest('.bar'))show(false)});
