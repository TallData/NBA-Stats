let methods;
const main = document.querySelector('main');
const season = y => y + '–' + String(+y + 1).slice(-2);
const score = n => Number(n).toFixed(2);
const escapeText = s => String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');
const select = (label, id, options) => '<label>'+label+'<select id="'+id+'">'+options.map(([v,t]) =>
  '<option value="'+escapeText(v)+'">'+escapeText(t)+'</option>').join('')+'</select></label>';
const value = id => document.getElementById(id).value;
const table = (fields, rows) => '<table><thead><tr>'+fields.map(h=>'<th>'+h+'</th>').join('')+
  '</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(c=>'<td>'+escapeText(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const normalize = s => s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().trim();
const metrics = [['total','Total'],['average','Average'],['peak','Peak'],['prime','Prime']];
const search = '<label>Find a player<input id="query" type="search" placeholder="Player name"></label>';
function leaderboard(out, rows, seasons) {
  out.innerHTML='<div class="meta"><b>'+rows.length.toLocaleString()+' seasons</b><span>Choose a player to see their career</span><a href="#methods">How TPVI works</a></div>'+
    '<table class="leaders"><thead><tr><th>Rank</th><th>Player</th><th>Season</th><th>Team</th><th>GP</th><th>PPG</th><th>RPG</th><th>APG</th><th>TPVI ↓</th></tr></thead><tbody></tbody></table><button class="more">Show more seasons</button>';
  const body=out.querySelector('tbody');
  const more=out.querySelector('.more');
  let limit=0;
  more.onclick=()=>{
    const page=rows.slice(limit,limit+25);
    body.insertAdjacentHTML('beforeend',page.map(([rank,name,year,points,r],i)=>
      '<tr><td>'+rank+'</td><td><button aria-expanded="false" data-index="'+(limit+i)+'">'+escapeText(name)+'</button></td><td>'+year+'</td><td>'+escapeText(r.team)+'</td><td>'+r.games+'</td>'+
      r.line.map((n,j)=>'<td style="--heat:'+Math.min(.46,.46*n/[36,17,12][j])+'">'+n.toFixed(1)+'</td>').join('')+
      '<td><b>'+points+'</b></td></tr>').join(''));
    limit+=page.length;
    more.hidden=limit>=rows.length;
  };
  more.onclick();
  body.onclick=e=>{
    const button=e.target.closest('button');
    if(!button) return;
    const close=button.getAttribute('aria-expanded')==='true';
    body.querySelector('.curve')?.remove();
    body.querySelector('[aria-expanded=true]')?.setAttribute('aria-expanded','false');
    if(close) return;
    button.setAttribute('aria-expanded','true');
    const r=rows[+button.dataset.index][4];
    const history=seasons.filter(s=>s.playerID===r.playerID).sort((a,b)=>a.year-b.year);
    const first=+history[0].year, last=+history.at(-1).year;
    const x=s=>last===first?260:34+450*(s.year-first)/(last-first);
    const y=s=>115-s.hybrid;
    const lines=history.map((s,i)=>((i&&s.year-history[i-1].year===1)?'L':'M')+x(s)+' '+y(s)).join(' ');
    const marks=history.map(s=>'<circle cx="'+x(s)+'" cy="'+y(s)+'" r="'+(s===r?6:3.5)+'" fill="'+(s===r?'#eb581b':'#00766e')+'"><title>'+season(s.year)+' · '+score(s.hybrid)+'</title></circle>').join('');
    const chart='<svg viewBox="0 0 520 142" role="img" aria-label="Career TPVI by season"><path stroke="#c9d5d2" d="M34 15H484 M34 65H484 M34 115H484"/><text x="1" y="19">100</text><text x="8" y="69">50</text><text x="17" y="119">0</text><path fill="none" stroke="#00766e" stroke-width="2.5" d="'+lines+'"/>'+marks+
      '<text x="34" y="135">'+season(first)+'</text>'+(first===last?'':'<text x="484" y="135" text-anchor="end">'+season(last)+'</text>')+'</svg>';
    button.closest('tr').insertAdjacentHTML('afterend','<tr class="curve"><td colspan="9"><div><aside><b>'+escapeText(r.player_name)+'</b><br>'+season(r.year)+' · '+escapeText(r.team)+' · '+r.games+' games<br>'+r.line.map((n,j)=>n+[' PPG',' RPG',' APG'][j]).join(' · ')+'<br><strong>● '+score(r.hybrid)+' TPVI</strong></aside>'+chart+'</div></td></tr>');
  };
}

function view({seasons, careers, defense}) {
  // Preserve source IDs and scores while making both names searchable.
  for (const rows of [seasons, careers]) for (const row of rows) {
    if (row.playerID === "johnsma02") row.player_name = "Magic Johnson";
  }
  const links = [...document.querySelectorAll('nav a')];
  const active = links.find(a=>a.hash===location.hash) || links[0];
  links.forEach(a=>a.toggleAttribute('aria-current',a===active));
  active.setAttribute('aria-current','page');
  function panel(title, note, controls='', label='NBA   /   TPVI 2.0 Classic') {
    main.innerHTML='<div class="intro"><div><div class="eyebrow">'+label+'</div><h1>'+title+'</h1><p>'+note+'</p></div><img src="arc.svg" alt=""></div>'+
      (controls?'<div class="filters">'+controls+'</div>':'')+'<div id="results"></div>';
    return document.getElementById('results');
  }
  function interactive(render) {
    main.oninput=render;
    render();
  }
  main.oninput=null;
  if(active.hash==='#methods'){
    main.innerHTML=methods;
    return;
  }
  if(active.hash==='#analysis'){
    const out=panel('Seasons by decade','Compare qualifying player-seasons with entries in the all-time top 100. The 1950s and 2020s cover partial decades.');
    const decades = [...new Set(seasons.map(r=>Math.floor(r.year/10)*10))].sort();
    out.innerHTML=table(['Decade','Rated seasons','Top 100'],decades.map(d=>{
      const group=seasons.filter(r=>r.year>=d && r.year<d+10);
      return [d+'s',group.length,group.filter(r=>+r.hybrid_rank<=100).length];
    }));
    return;
  }
  if(active.hash==='#players'){
    const options=careers.map(r=>[r.playerID,r.player_name]).sort((a,b)=>a[1].localeCompare(b[1]));
    const out=panel('Head to head','Compare rated seasons by career order. Bars show Classic scores relative to 100.',
      select('Player','left',options)+select('Compare with','right',options));
    document.getElementById('left').value='jamesle01';
    document.getElementById('right').value='jordami01';
    interactive(()=>{
      const history=id=>seasons.filter(r=>r.playerID===value(id)).sort((a,b)=>a.year-b.year);
      const a=history('left'), b=history('right');
      const bar=(r,color)=>r?season(r.year)+' · '+score(r.hybrid)+'<div class="track"><div style="background:'+color+';width:'+Math.min(100,+r.hybrid)+'%"></div></div>':'—';
      out.innerHTML='<table><thead><tr><th>'+escapeText(a[0].player_name)+'</th><th>'+escapeText(b[0].player_name)+'</th></tr></thead><tbody>'+
        Array.from({length:Math.max(a.length,b.length)},(_,i)=>'<tr><td>'+bar(a[i],'#106354')+'</td><td>'+bar(b[i],'#b45627')+'</td></tr>').join('')+'</tbody></table>';
    });
    return;
  }
  const tdi=active.hash==='#defense', career=active.hash==='#careers';
  const years=[...new Set(seasons.map(r=>r.year))].sort().reverse();
  const coverage=[...new Set(defense.map(r=>r.season))].sort().reverse();
  const out=tdi?panel('TallData Defensive Index','Compare defenders within one season. Eight factors, 2017–18 through 2020–21.',
    select('Season','year',coverage.map(y=>[y,y]))+search,'Independent research / Beta'):
    career?panel('Career leaders','Average requires five rated seasons. Prime uses five consecutive rated seasons.',
      select('Rank by','metric',metrics)+search):
    panel('The Best Seasons In NBA History','Compare 19,057 player-seasons from 1951–52 through 2025–26. TallData’s Player Value Index (TPVI) rates each player against the league that year.',
      select('Season','year',[['','All seasons'],...years.map(y=>[y,season(y)])])+search+
      select('Show','scope',[['all','All performances'],['peak','Best per player']]));
  interactive(()=>{
    const metric=career?value('metric'):'';
    const label=career?metrics.find(([k])=>k===metric)[1]:tdi?'TDI':'TPVI';
    let rows;
    if(career){
      const key=metric+'_rank';
      rows=careers.filter(r=>r[key]).sort((a,b)=>a[key]-b[key]).map(r=>[r[key],r.player_name,
        metric==='peak'?season(r.peak_year):metric==='prime'?r.prime_start+'–'+String(+r.prime_start+5).slice(-2):r.seasons,score(r[metric])]);
    }else if(tdi){
      rows=defense.filter(r=>r.season===value('year')).map(r=>[r.rank,r.player,r.pos,score(r.tdi),r]);
    }else{
      const seen=new Set(), year=value('year'), peak=value('scope')==='peak';
      rows=seasons.filter(r=>(!year||r.year===year)&&(!peak||(!seen.has(r.playerID)&&seen.add(r.playerID))))
        .map((r,i)=>[i+1,r.player_name,season(r.year),score(r.hybrid),r]);
    }
    const q=normalize(value('query'));
    if(q) rows=rows.filter(r=>normalize(r[1]+(r[1]==='Magic Johnson'?' Earvin Johnson':'')).includes(q));
    if(!rows.length){out.innerHTML='<p>No matching players. Try another name or filter.</p>';return;}
    if(!tdi && !career) return leaderboard(out,rows,seasons);
    out.innerHTML='<div class="podium">'+rows.slice(0,3).map(([rank,name,detail,n])=>
      '<div class="card"><div class="eyebrow">#'+rank+' / '+detail+(career&&['total','average'].includes(metric)?' seasons':'')+'</div><h3>'+escapeText(name)+'</h3><strong>'+n+'</strong></div>').join('')+'</div>';
    if(tdi){
      const r=rows[0][4];
      out.innerHTML+='<details><summary style="cursor:pointer;padding:16px 0">'+escapeText(r.player)+' · defensive factors</summary>'+
        Object.entries({events:'Steals and blocks',rebounding:'Defensive rebounding',suppression:'Shooting suppression',rim:'Rim protection',onoff:'On/off',team:'Team defense',versatility:'Versatility',difficulty:'Matchup difficulty'}).map(([k,v])=>'<div class="meter">'+v+' · '+score(r[k])+'<div class="track"><div style="width:'+Number(r[k])+'%"></div></div></div>').join('')+'</details>';
    }
    const detail=tdi?'Pos':career?(metric==='prime'?'Years':metric==='peak'?'Season':'Years'):'Season';
    out.innerHTML+='<h3>'+rows.length.toLocaleString()+' results</h3><section></section><button>Show more</button>';
    let limit=0;
    const more=out.querySelector('button');
    more.onclick=()=>{
      limit+=25;
      out.querySelector('section').innerHTML=table(['#','Player',detail,label],rows.slice(0,limit).map(r=>r.slice(0,4)));
      more.hidden=limit>=rows.length;
    };
    more.onclick();
  });
}
Promise.all([fetch('ratings.json').then(r=>r.json()), fetch('methods.html').then(r=>r.ok?r.text():'Methods unavailable.') .catch(()=>'Methods unavailable.')]).then(([data,guide])=>{
  methods=guide;
  window.onhashchange=()=>view(data);
  view(data);
}).catch(()=>main.textContent='Unable to load rankings. Please reload the page.');
