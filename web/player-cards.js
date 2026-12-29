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
  `;
  document.head.append(style);
  // Keep typography and table styles independent of the host article.
  const host = document.createElement('div');
  document.body.append(host);
  const shadow = host.attachShadow({mode:'open'});
  const css = document.createElement('style');
  css.textContent = `
    dialog{width:min(420px,90vw);max-height:92dvh;padding:0;border:none;border-radius:14px;color:#16344a;background:white;font:16px Arial;text-align:left;letter-spacing:normal;text-transform:none;overscroll-behavior:contain}
    dialog::backdrop{background:#051d32aa}
    header{background:#102f46;color:white;padding:18px;font-weight:bold}
    img{display:block;margin:auto;width:160px;height:116px;object-fit:contain}
    h2{margin:8px 0;font-size:28px;letter-spacing:-1px}
    article{padding:16px}
    small{font-size:12px;color:#00746c}
    button{float:right;border-radius:20px;padding:8px 12px;border:1px solid #00746c;color:#00746c;background:white;cursor:pointer}
    .stats{display:flex;justify-content:space-between;margin:12px 0 14px;font-weight:bold}
    .stats span{display:block;font-size:23px}
    table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
    td,th{padding:6px 2px;font-size:14px;border-bottom:1px solid #ccd7df;white-space:nowrap}
    caption{font-size:13px;margin-bottom:3px}
    summary{cursor:pointer;color:#00665d;font-size:14px;font-weight:bold;padding:10px 0}
    svg{width:100%;display:block;max-height:42px}
    .trend td,.trend th{text-align:right;padding:4px 2px}
    .trend th:first-child{text-align:left}
    .trend td:first-of-type{width:40%}
    .trend td:last-child{font-weight:bold;color:#ad400c}
    @media(max-width:350px){article{padding:12px}td,th{font-size:12px}}
  `;
  const card = document.createElement('dialog');
  card.id = 'td-card';
  card.setAttribute('aria-labelledby','td-player');
  shadow.append(css,card);
  card.onclick = e => { if (e.target === card || e.target.closest('button')) card.close(); };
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
    const season = live ? escape(data.season) : p.year+'–'+String(p.year+1).slice(-2);
    const date = new Date(data.through+'T00:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',month:'short',day:'numeric',year:'numeric'});
    const games = live ? [...p.log].reverse() : [];
    const table = (rows,title) => `<table><caption>${title}</caption>
      <thead><tr>${['Date','Opp','MIN','PTS','REB','AST'].map(k=>'<th>'+k+'</th>').join('')}</tr></thead>
      <tbody>${rows.map(([day,pts,reb,ast,opp,min])=>'<tr>'+[day.slice(5),opp??'—',min??'—',pts,reb,ast].map(v=>'<td>'+escape(v)+'</td>').join('')+'</tr>').join('')}</tbody></table>`;
    card.innerHTML = `<header><button autofocus>Close ×</button>${escape(p.team)} · ${season}
      <h2 id="td-player">${escape(p.name)}</h2></header>
      <article><small>${live?'Season through '+date:'Best recorded Classic season'}</small>
      <div class="stats">${['PPG','RPG','APG','GP'].map((k,i)=>`<div>${k}<span>${i===3?n:p.season[i].toFixed(1)}</span></div>`).join('')}</div>
      ${live?`${table(games.slice(0,3),n>=3?'Last three appearances':'Recent appearances')}
      <details open><summary>Season trends</summary>
      <table class="trend"><thead><tr><th>Stat</th><th>Game log</th><th>Season</th><th>Last ${Math.min(n,5)}</th></tr></thead>
      <tbody>${['PTS','REB','AST'].map((k,i)=>`<tr><th>${k}</th><td>${spark(p.log,i,p.season[i])}</td><td>${p.season[i].toFixed(1)}</td><td>${p.recent[i].toFixed(1)}</td></tr>`).join('')}</tbody></table>
      <small>Orange marks recent games. Dashes show the average. Each row has its own scale.</small></details>
      ${n>3?`<details><summary>All ${n} appearances</summary>${table(games,'Newest first')}</details>`:''}`:''}
      <p>${live?'Season':'Historical'} Classic · ${p.score == null?'Unranked':p.score.toFixed(2)}${p.rank?' · #'+Number(p.rank):''}</p>
      <small>${live?'Game log and photo via ESPN · Provisional ':''}TallData Classic</small></article>`;
    if (live && /^\d+$/.test(p.id)) {
      const photo = new Image();
      photo.alt = '';
      photo.referrerPolicy = 'no-referrer';
      photo.onerror = () => photo.remove();
      photo.src = 'https://a.espncdn.com/i/headshots/nba/players/full/'+p.id+'.png';
      card.querySelector('h2').before(photo);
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
