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

// Al cambiar de ancho, el control que tenía foco puede dejar de ser visible.
const compact = window.matchMedia('(max-width: 860px)');
const quickIntegral = document.querySelector('.movil-integral');
let previousFocus = null;
document.addEventListener('focusin',event => { previousFocus = event.target; });
document.addEventListener('focusout',event => {
  if (event.target.getClientRects().length) previousFocus = null;
});
compact.addEventListener('change',event => {
  const active = document.activeElement === document.body ? previousFocus : document.activeElement;
  show(false);
  if (!active) return;
  if (event.matches && nav.contains(active)) {
    (active.href === quickIntegral.href ? quickIntegral : button).focus();
  } else if (!event.matches && active === button) {
    nav.querySelector('a').focus();
  } else if (!event.matches && active === quickIntegral) {
    nav.querySelector('.nav-integral').focus();
  }
});
