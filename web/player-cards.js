// Shared by the research reader, game briefs and standalone features.
(async () => {
  const root = document.querySelector('#reader') || document.querySelector('main') || document.body;
  const urls = ['players.json'];
  if (location.hostname === 'talldata.github.io')
    urls.unshift('https://raw.githubusercontent.com/TallData/NBA-Stats/gh-pages/players.json');
  let data;
  for (const url of urls) {
    try {
      const response = await fetch(url, {cache:'no-cache', signal:AbortSignal.timeout(7000)});
      if (response.ok) { data = await response.json(); break; }
    } catch { /* Keep the article readable offline. */ }
  }
  if (!data?.players) return;
  const style = document.createElement('style');
  style.textContent = `
    button.td-name{all:unset;display:inline;cursor:pointer;color:inherit;text-decoration:underline dotted #00877e;text-underline-offset:3px}
    button.td-name:is(:focus-visible,:hover){outline:2px solid #00877e;outline-offset:2px}
    dialog#td-card{box-sizing:border-box;position:fixed;inset:0;margin:auto;width:min(440px,94vw);max-width:none;max-height:90dvh;overflow:auto;padding:20px;background:white;color:#152d35;border:0;border-top:5px solid #00766e;border-radius:12px;font:15px/1.45 system-ui;text-align:left;font-variant-numeric:tabular-nums}
    #td-card::backdrop{background:#0c202ab8}
    #td-card .td-close{all:revert;float:right;cursor:pointer;font:24px system-ui;border:none;border-radius:50%;width:38px;height:38px}
    #td-card img{float:left;width:23%;margin-right:10px;background:#edf6f5;border-radius:8px}
    #td-card h2{margin:0;font:700 23px/1.15 Georgia;color:inherit}
    #td-card small{font:12px/1.5 system-ui;color:#46616a}
    #td-card .td-row{display:grid;grid-template-columns:1fr 1.7fr 1fr 1fr;align-items:center;text-align:right;padding:9px 0;border-bottom:1px solid #dae3e3}
    #td-card .td-row>*:first-child{text-align:left}
    #td-card svg{width:100%;height:auto;display:block}
    #td-card .td-note{clear:both;padding-top:16px;font-size:13px}
    #td-card .td-rating{background:#eef6f5;padding:10px;margin-top:14px;font-size:13px}
    #td-card summary{cursor:pointer;font-weight:600;margin-top:12px}
  `;
  document.head.append(style);
  const card = document.createElement('dialog');
  card.id = 'td-card';
  card.setAttribute('aria-labelledby','td-player');
  document.body.append(card);
  card.onclick = e => { if (e.target === card || e.target.closest('.td-close')) card.close(); };
  const escape = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  function spark(log, i, avg) {
    const vals = log.map(g => g[i+1]);
    const y = v => 35 - 31*v/Math.max(1,...vals);
    const points = vals.map((v,j) => [3+114*j/Math.max(1,vals.length-1),y(v)]);
    const [x,last] = points.at(-1);
    return `<svg viewBox="0 0 120 40" aria-hidden="true">
      <path d="M0 ${y(avg)}h120" stroke="#85999a" stroke-dasharray="3 3"/>
      <polyline points="${points.join(' ')}" fill="none" stroke="#00766e" stroke-width="1.8"/>
      <polyline points="${points.slice(-5).join(' ')}" fill="none" stroke="#c44a12" stroke-width="2.4"/>
      <circle cx="${x}" cy="${last}" r="3" fill="#c44a12"/></svg>`;
  }
  function open(p) {
    const live = !!p.log, n = live ? p.log.length : p.gp;
    const label = live ? `${escape(data.season)} · Through ${escape(data.through)}` :
      `Best Classic season · ${p.year}–${String(p.year+1).slice(-2)}`;
    card.innerHTML = `<button class="td-close" aria-label="Close player card">×</button>
      <h2 id="td-player">${escape(p.name)}</h2><small>${escape(p.team)} · ${n} GP</small>
      <div class="td-note">${label}</div>
      <div class="td-row"><small>Per game</small><small>${live?'Game log':''}</small><small>Season</small><small>${live?'Last '+Math.min(5,n):''}</small></div>
      ${['PTS','REB','AST'].map((stat,i)=>`<div class="td-row"><b>${stat}</b><span>${live?spark(p.log,i,p.season[i]):''}</span>
        <span>${p.season[i].toFixed(1)}</span><b>${live?p.recent[i].toFixed(1):''}</b></div>`).join('')}
      ${live?`<small>Oldest to newest · Dashed line shows season average. Orange marks recent appearances. Each row has its own scale.</small>
      <details><summary>All appearances</summary><div class="td-row"><b>Date</b><b>PTS</b><b>REB</b><b>AST</b></div>
      ${p.log.slice().reverse().map(g=>'<div class="td-row">'+g.map(v=>'<span>'+escape(v)+'</span>').join('')+'</div>').join('')}</details>`:'<small>Historical season averages only.</small>'}
      <div class="td-rating">${live?'Provisional ':''}TPVI Classic · ${p.score == null?'Unranked':p.score.toFixed(2)}${p.rank?' · #'+Number(p.rank):''}</div>`;
    if (live && /^\d+$/.test(p.id)) {
      const photo = new Image();
      photo.alt = '';
      photo.onerror = () => photo.remove();
      photo.src = 'https://a.espncdn.com/i/headshots/nba/players/full/'+p.id+'.png';
      card.prepend(photo);
    }
    card.showModal();
    card.scrollTop = 0;
  }

  // Only link unique full names. Preserve original spelling and existing controls.
  const key = s => s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[.’']/g,'');
  const names = new Map();
  function index(list) {
    const group = new Map();
    for (const p of list) {
      const k = key(p.name);
      if (k.includes(' ')) group.set(k, group.has(k) ? null : p);
    }
    group.forEach((p,k)=>names.set(k,p));
  }
  index(data.history);
  index(Object.entries(data.players).map(([id,p])=>({...p,id})));
  function link(node) {
    if (!node.parentElement || node.parentElement.closest('button,a,script,style,svg,textarea,summary,select,[role=button],#td-card')) return;
    const words = [...node.data.matchAll(/[\p{L}\p{M}.’'-]+/gu)];
    let offset = 0;
    const fragment = document.createDocumentFragment();
    for (let i=0; i<words.length-1; i++) {
      for (let j=Math.min(i+4,words.length-1); j>i; j--) {
        const start = words[i].index;
        const end = words[j].index + words[j][0].replace(/([’']s|[.])$/, '').length;
        const name = node.data.slice(start,end);
        const p = names.get(key(name).replace(/\s+/g,' '));
        if (!p) continue;
        const button = document.createElement('button');
        button.type='button';
        button.className='td-name';
        button.textContent=name;
        button.setAttribute('aria-haspopup','dialog');
        button.onclick=()=>open(p);
        fragment.append(node.data.slice(offset,start),button);
        offset=end;
        i=j;
        break;
      }
    }
    if (offset) { fragment.append(node.data.slice(offset)); node.replaceWith(fragment); }
  }
  function scan(container) {
    const walker = document.createTreeWalker(container,NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(link);
  }
  function watch(container) {
    const observer = new MutationObserver(records => {
      observer.disconnect();
      for (const record of records) for (const node of record.addedNodes) {
        if (!node.isConnected) continue;
        if (node.nodeType === Node.TEXT_NODE) link(node);
        else scan(node);
      }
      observer.observe(container,{childList:true,subtree:true});
    });
    scan(container);
    observer.observe(container,{childList:true,subtree:true});
  }
  watch(root);
  const feed = document.querySelector('#feed');
  if (feed && !root.contains(feed)) watch(feed);
})();
