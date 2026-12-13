(() => {
  const dialog = document.getElementById('pc-lookup');
  const note = dialog.querySelector('p');
  const links = dialog.querySelector('div');
  let request;
  dialog.onclose = () => {
    request?.abort();
    links.replaceChildren();
  };
  async function lookup() {
    note.textContent = 'Checking payout addresses…';
    dialog.showModal();
    request = new AbortController();
    const {signal} = request;
    try {
      const res = await fetch('/clients?payouts=1', {cache:'no-store', redirect:'error', credentials:'same-origin', signal});
      if (!res.ok) throw Error();
      const addresses = Object.keys(await res.json()).filter(a => /^(?:bc1|[13])[a-zA-Z0-9]{20,87}$/.test(a));
      if (signal.aborted) return;
      note.textContent = addresses.length ?
        'Choose an address to open its payout history on pool.paperclip-xbt.xyz.' :
        'No active Paperclip miners found. Check the pool connection and recent shares in Clients.';
      for (const address of addresses) {
        const link = document.createElement('a');
        link.href = 'https://pool.paperclip-xbt.xyz/address/#address=' + encodeURIComponent(address);
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.textContent = address;
        links.append(link);
      }
    } catch {
      if (!signal.aborted) note.textContent = 'Could not load addresses. Sign in on the Clients tab and check the pool connection.';
    }
  }
  function render() {
    const button = document.querySelector('.pc-payout');
    if (button.dataset.active !== '1') dialog.close();
    else button.onclick = lookup;
    for (const cell of document.querySelectorAll('.pc-shares td')) {
      const [count, diff] = cell.textContent.trim().split(/\s+(?=\()/);
      if (!diff) continue;
      const detail = document.createElement('small');
      detail.textContent = diff;
      cell.replaceChildren(count, detail);
    }
  }
  document.addEventListener('pc-sample', render);
  render();
})();
