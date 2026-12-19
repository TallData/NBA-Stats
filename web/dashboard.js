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
function view({seasons, careers, defense}) {
  const links = [...document.querySelectorAll('nav a')];
  const active = links.find(a=>a.hash===location.hash) || links[0];
  links.forEach(a=>a.toggleAttribute('aria-current',a===active));
  active.setAttribute('aria-current','page');
  function panel(title, note, controls='', label='TPVI 2.0 / Classic') {
    main.innerHTML='<div class="eyebrow">'+label+'</div><h2>'+title+'</h2><p>'+note+'</p>'+
      (controls?'<div class="filters">'+controls+'</div>':'')+'<div id="results"></div>';
    return document.getElementById('results');
  }
  function interactive(render) {
    main.oninput=render;
    render();
  }
  main.oninput=null;
  if(active.hash==='#methods'){
    panel('How Classic works','Scores compare players with their own season. Eligibility requires 20 games, 10 minutes per game, valid true shooting and positive team shooting tempo. Filtering preserves the original comparison pool.').innerHTML=
      table(['Component','Weight'],[['Scoring','15%'],['Efficiency','22⅔%'],['Playmaking','17%'],['Possession','17%'],['Responsibility','17%'],['Availability','11⅓%']])+
      '<p>Scoring blends its seasonal percentile equally with 50 plus 20 times the seasonal z-score of tempo-adjusted scoring. Classic is a composite and can exceed 100. TDI remains separate pending independent validation.</p><a href="https://github.com/TallData/NBA-Stats#readme">Read the methodology and validation results</a>';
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
    panel('Season leaders','Explore 19,057 rated seasons. Each Classic score compares a player with peers from the same season.',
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
        .map((r,i)=>[i+1,r.player_name,season(r.year),score(r.hybrid)]);
    }
    const q=normalize(value('query'));
    if(q) rows=rows.filter(r=>normalize(r[1]).includes(q));
    if(!rows.length){out.innerHTML='<p>No matching players. Try another name or filter.</p>';return;}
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
fetch('ratings.json').then(r=>r.json()).then(data=>{
  window.onhashchange=()=>view(data);
  view(data);
}).catch(()=>main.textContent='Unable to load rankings. Please reload the page.');
