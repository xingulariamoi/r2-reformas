(() => {
  const panel = document.querySelector('#consulta');
  if (!panel || typeof panel.showModal !== 'function') return;
  const town = panel.querySelector('#municipio');
  const job = panel.querySelector('#trabajo');
  const customTown = panel.querySelector('#otro-municipio');
  const customJob = panel.querySelector('#otro-trabajo');
  const preview = panel.querySelector('#borrador');
  const next = panel.querySelector('#continuar');
  const direct = panel.querySelector('#directo');
  const choices = [...job.options];
  let original = '';
  let opener = null;
  function refresh() {
    customTown.parentElement.hidden = town.value !== 'otro';
    customJob.parentElement.hidden = job.value !== 'otro';
    const place = town.value === 'otro' ? customTown.value.trim() : town.value;
    let message = job.selectedOptions[0].dataset.msg;
    if (job.value === 'otro' && customJob.value.trim()) {
      const detail = customJob.value.trim();
      message = /^(?:[¡¿]?hola|buenos días|buenas(?: tardes| noches)?)(?:[.!?,\s]|$)/iu.test(detail)
        ? detail : 'Hola. ' + detail;
    }
    if (place) {
      if (job.value === 'otro' || !choices.some(opt => opt.dataset.msg === message)) {
        message = message.replace(/([^.!?])$/, '$1.') + ' La obra es en ' + place + '.';
      } else {
        message = message.replace(/[.]$/, '') + ' en ' + place + '.';
      }
    }
    preview.textContent = message;
    const url = new URL(direct.href);
    url.searchParams.set('text', message);
    next.href = url.href;
  }
  for (const link of document.querySelectorAll('a[href^="https://wa.me/"]')) {
    if (panel.contains(link)) continue;
    link.setAttribute('aria-haspopup','dialog');
    link.setAttribute('aria-controls',panel.id);
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      opener = link;
      const message = new URL(link.href).searchParams.get('text');
      if (message !== original) {
        original = message;
        const custom = [...job.options].find(opt => opt.value === 'reportaje');
        if (custom) custom.remove();
        const match = [...job.options].find(opt => opt.dataset.msg === original);
        if (!match) {
          const story = new Option('Consulta sobre el reportaje', 'reportaje');
          story.dataset.msg = original;
          job.add(story);
        }
        job.value = match ? match.value : 'reportaje';
        customJob.value = '';
      }
      refresh();
      panel.showModal();
      panel.scrollTop = 0;
      town.focus({preventScroll:true});
    });
  }
  panel.addEventListener('input',refresh);
  panel.addEventListener('change',refresh);
  panel.querySelector('#cerrar').addEventListener('click', () => panel.close());
  panel.addEventListener('close', () => opener?.focus({preventScroll:true}));
  panel.addEventListener('click',event => {
    const rect = panel.getBoundingClientRect();
    if (event.target === panel && (event.clientX < rect.left || event.clientX > rect.right ||
      event.clientY < rect.top || event.clientY > rect.bottom)) panel.close();
  });
})();
