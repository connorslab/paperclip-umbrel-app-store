(() => {
  const chart = document.getElementById('pc-chart');
  const rate = document.getElementById('pc-rate');
  const canvas = chart.querySelector('canvas');
  const tip = chart.querySelector('output');
  const ctx = canvas.getContext('2d');
  const key = 'paperclip-datum:hashrate:1';
  const day = 86400000;
  const format = new Intl.DateTimeFormat(undefined, {hour:'2-digit',minute:'2-digit'});
  const ranges = chart.querySelectorAll('button');
  let span = 900000, history = [], points = [], selected = -1, storage = true;
  function sample() {
    const field = document.getElementById('pc-estimate');
    const match = field?.textContent.trim().match(/^([0-9]+(?:\.[0-9]+)?)\s+Th\/sec$/i);
    const now = Date.now();
    if (!match || !Number.isFinite(+match[1])) {
      rate.textContent = '—';
      draw();
      return;
    }
    const value = +match[1];
    rate.textContent = value.toFixed(2);
    if (storage) {
      try {
        const saved = JSON.parse(localStorage.getItem(key));
        if (Array.isArray(saved)) history = saved;
      } catch { /* Retain the in-memory series. */ }
    }
    history = history.filter(p => Array.isArray(p) && Number.isFinite(p[0]) && p[0] >= now-day &&
      p[0] <= now && Number.isFinite(p[1]) && p[1] >= 0).sort((a,b) => a[0]-b[0]);
    // A second tab or a manual refresh in this interval replaces the last observation.
    if (history.length && now-history.at(-1)[0] < 10000 && (history.at(-1)[1] === 0) === (value === 0)) history.pop();
    history.push([now,value]);
    try { localStorage.setItem(key, JSON.stringify(history)); }
    catch {
      storage = false;
      document.getElementById('pc-history-note').textContent = 'History lasts until this tab closes. Dashed lines connect missing readings. Red marks show measured zeroes.';
    }
    selected = -1;
    draw();
  }
  function draw() {
    const box = canvas.getBoundingClientRect();
    const w = box.width, h = box.height;
    if (!w || !h) return;
    const dpr = Math.min(devicePixelRatio || 1, 3);
    canvas.width = Math.round(w*dpr);
    canvas.height = Math.round(h*dpr);
    ctx.scale(dpr,dpr);
    const style = getComputedStyle(chart);
    const color = name => style.getPropertyValue(name).trim();
    const end = Date.now(), start = end-span;
    points = history.filter(p => p[0] >= start && p[0] <= end);
    const max = Math.max(0,...points.map(p=>p[1]));
    const unit = Math.pow(10,Math.floor(Math.log10(max || 1))-1);
    const top = max ? Math.ceil(max*1.08/(unit*4))*unit*4 : 1;
    const left = 55, right = w-9, bottom = h-29;
    const x = t => left+(t-start)/span*(right-left);
    const y = v => bottom-v/top*(bottom-10);
    ctx.font = '600 11px Manrope, sans-serif';
    ctx.lineWidth = 1;
    ctx.textAlign = 'right';
    ctx.fillStyle = color('--muted');
    ctx.strokeStyle = color('--edge');
    for (let i=0;i<=4;i++) {
      const value = top*i/4;
      const label = value ? Number(value.toPrecision(3)).toString() : '0';
      ctx.fillText(label,left-9,y(value)+4,left-11);
      ctx.beginPath();
      ctx.moveTo(left,y(value)); ctx.lineTo(right,y(value)); ctx.stroke();
    }
    const ticks = w<490?3:6;
    for (let i=0;i<=ticks;i++) {
      ctx.textAlign = i===0?'left':i===ticks?'right':'center';
      ctx.fillText(i===ticks?'Now':format.format(start+span*i/ticks),left+(right-left)*i/ticks,h-6);
    }
    function dot(p,r) {
      ctx.beginPath();ctx.arc(x(p[0]),y(p[1]),r,0,Math.PI*2);ctx.fill();
    }
    const gradient = ctx.createLinearGradient(0,0,0,bottom);
    gradient.addColorStop(0,'rgba(255,100,38,.27)');
    gradient.addColorStop(1,'rgba(255,100,38,.02)');
    const segments = [];
    for (const p of points) {
      if (!segments.length || p[0]-segments.at(-1).at(-1)[0]>25000) segments.push([]);
      segments.at(-1).push(p);
    }
    ctx.strokeStyle = color('--accent');
    ctx.lineWidth = 2.3;
    ctx.lineJoin = 'round';
    let last;
    for (const group of segments) {
      if (last) {
        ctx.save();
        ctx.setLineDash([4, 4]);
        ctx.lineWidth = 1.6;
        ctx.strokeStyle = color('--muted');
        ctx.beginPath();
        ctx.moveTo(x(last[0]), y(last[1]));
        ctx.lineTo(x(group[0][0]), y(group[0][1]));
        ctx.stroke();
        ctx.lineTo(x(group[0][0]), bottom);
        ctx.lineTo(x(last[0]), bottom);
        ctx.fillStyle = gradient;
        ctx.fill();
        ctx.restore();
      }
      last = group.at(-1);
      ctx.fillStyle = color('--accent');
      if (group.length===1) {dot(group[0],3);continue;}
      ctx.beginPath();
      for (const p of group) ctx.lineTo(x(p[0]),y(p[1]));
      ctx.stroke();
      ctx.lineTo(x(group.at(-1)[0]),bottom);
      ctx.lineTo(x(group[0][0]),bottom);
      ctx.closePath();ctx.fillStyle = gradient;ctx.fill();
    }
    ctx.fillStyle = color('--accent');
    if (points.length) dot(points.at(-1),4);
    ctx.fillStyle = ctx.strokeStyle = color('--zero');
    for (const group of segments) {
      let start = null;
      for (let i = 0; i < group.length; ++i) {
        if (group[i][1] !== 0) continue;
        start ??= group[i];
        if (group[i+1]?.[1] === 0) continue;
        ctx.beginPath();
        ctx.moveTo(x(start[0]), bottom);
        ctx.lineTo(x(group[i][0]), bottom);
        ctx.stroke();
        dot(start,3); dot(group[i],3);
        start = null;
      }
    }
    if (points.length<2) {
      ctx.fillStyle=color('--muted');ctx.textAlign='center';
      ctx.fillText(points.length?'Waiting for the next reading':'No readings in this window',(left+right)/2,bottom*.62,right-left);
    }
    const p = points[selected];
    tip.hidden = !p;
    if (p) {
      ctx.fillStyle=color('--ink'); dot(p,4);
      tip.textContent=new Date(p[0]).toLocaleTimeString()+' · '+p[1].toFixed(2)+' TH/s';
      tip.style.left=Math.max(0,Math.min(w-tip.offsetWidth,x(p[0])-tip.offsetWidth/2))+'px';
      tip.style.top=Math.max(0,y(p[1])-45)+'px';
    }
  }
  for (const b of ranges) b.onclick=()=>{
    for(const option of ranges)option.setAttribute('aria-pressed',String(option===b));
    span=Number(b.dataset.minutes)*60000;selected=-1;draw();
  };
  canvas.onpointermove = e => {
    const t=Date.now()-span+span*(e.offsetX-55)/(canvas.clientWidth-64);
    let nearest=-1, distance=Infinity;
    points.forEach((p,i)=>{if(Math.abs(p[0]-t)<distance){distance=Math.abs(p[0]-t);nearest=i;}});
    selected = distance<Math.max(15000,span*14/canvas.clientWidth)?nearest:-1;
    draw();
  };
  canvas.onpointerleave=canvas.onblur=()=>{selected=-1;draw();};
  canvas.onkeydown=e=>{
    if(!['ArrowLeft','ArrowRight','Escape'].includes(e.key))return;
    e.preventDefault();
    selected=e.key==='Escape'?-1:selected<0?points.length-1:
      Math.min(points.length-1,Math.max(0,selected+(e.key==='ArrowRight'?1:-1)));
    draw();
  };
  new ResizeObserver(draw).observe(canvas);
  new MutationObserver(draw).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  document.addEventListener('pc-sample',sample);
  document.fonts.ready.then(draw);
  sample();
})();
