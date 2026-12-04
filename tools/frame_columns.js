
(() => {
  // which pair of columns the move tables show: damage + hit level, or
  // frames on block + on hit. Both are in the page; this only switches them.
  const columnButtons = {dmg: 'cdm', fd: 'cfd'};
  function setColumns(mode) {
    if (!columnButtons[mode]) mode = 'dmg';
    document.body.classList.toggle('fd-mode', mode === 'fd');
    Object.entries(columnButtons).forEach(([key, id]) => {
      const active = key === mode;
      const button = document.getElementById(id);
      button.classList.toggle('on', active);
      button.setAttribute('aria-pressed', String(active));
    });
    try { localStorage.setItem('tk-cols', mode); } catch (_) {}
  }
  let columns = 'dmg';
  try { columns = localStorage.getItem('tk-cols') || 'dmg'; } catch (_) {}
  setColumns(columns);
  Object.entries(columnButtons).forEach(([mode, id]) => {
    document.getElementById(id).addEventListener('click', () => setColumns(mode));
  });
})();
