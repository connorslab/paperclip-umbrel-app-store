(() => {
  const root = document.documentElement;
  const theme = document.getElementById('pc-theme');
  function read(key) { try { return localStorage.getItem(key); } catch {} }
  function save(key, value) { try { localStorage.setItem(key, value); } catch {} }
  function setTheme(value) {
    root.dataset.theme = value;
    theme.setAttribute('aria-label', value === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
  }
  setTheme(read('paperclip-theme') || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light'));
  theme.onclick = () => {
    setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark');
    save('paperclip-theme', root.dataset.theme);
  };

  // Only the read-only views opt in. Config, authentication and command responses never poll.
  const bar = document.getElementById('pc-live');
  if (!bar) return;
  const enabled = bar.querySelector('input');
  const refresh = bar.querySelector('button');
  const state = bar.querySelector('span');
  const tables = document.querySelector('.tables-container');
  const stamp = () => { state.textContent = 'Updated ' + new Date().toLocaleTimeString(); };
  enabled.checked = read('paperclip-live') !== 'off';
  stamp();
  let timer, active;
  function schedule() {
    clearTimeout(timer);
    if (!document.hidden && enabled.checked) timer = setTimeout(() => update(false), 15000);
  }
  const interacting = () => (tables.contains(document.activeElement) && !document.activeElement.closest('.pc-payout')) ||
    !window.getSelection().isCollapsed || tables.querySelector(':active');
  async function update(manual) {
    if (active || document.hidden) return;
    if (!manual && interacting()) return schedule();
    active = new AbortController();
    const timeout = setTimeout(() => active.abort(), 10000);
    refresh.disabled = true;
    try {
      const res = await fetch(location.pathname + location.search, {
        signal: active.signal, cache: 'no-store', redirect: 'error', credentials: 'same-origin'
      });
      if (!res.ok) throw Error('Unavailable');
      const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
      const next = doc.querySelector('.tables-container');
      if (!next || !doc.querySelector('#pc-live') ||
          !doc.querySelector('.menu-container [aria-current]')?.isEqualNode(document.querySelector('.menu-container [aria-current]'))) throw Error('Unexpected page');
      // The original action script carries a CSRF token. Never mix sessions.
      if (next.querySelector('[name=csrf]')?.value !== tables.querySelector('[name=csrf]')?.value) {
        enabled.checked = false;
        state.textContent = 'Session changed. Reload this page.';
        return;
      }
      if (document.hidden || (!manual && (!enabled.checked || interacting()))) return;
      next.querySelectorAll('script').forEach(el => el.remove());
      const oldEndpoint = tables.querySelector('#stratum_endpoint');
      const endpoint = next.querySelector('#stratum_endpoint');
      if (endpoint && oldEndpoint && endpoint.textContent.startsWith('port ') && oldEndpoint.textContent.endsWith(':' + endpoint.textContent.slice(5))) endpoint.parentElement.replaceWith(oldEndpoint.parentElement.cloneNode(true));
      const scroll = Array.from(tables.querySelectorAll('.table-container'), el => el.scrollLeft);
      tables.replaceChildren(...next.childNodes);
      tables.querySelectorAll('.table-container').forEach((el, i) => el.scrollLeft = scroll[i] || 0);
      stamp();
      document.dispatchEvent(new Event('pc-sample'));
    } catch {
      const payouts = tables.querySelector('.pc-payout');
      if (payouts) {
        payouts.hidden = true;
        document.getElementById('pc-lookup').close();
      }
      if (!document.hidden) state.textContent = 'Refresh failed. Showing previous data.';
    } finally {
      clearTimeout(timeout);
      active = null;
      refresh.disabled = false;
      schedule();
    }
  }
  enabled.onchange = () => {
    save('paperclip-live', enabled.checked ? 'on' : 'off');
    if (enabled.checked) update(false);
    else schedule();
  };
  refresh.onclick = () => update(true);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { clearTimeout(timer); active?.abort(); }
    else if (enabled.checked) update(false);
  });
  schedule();
})();
