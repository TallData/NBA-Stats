const dialog=document.querySelector('dialog');
const reader=document.querySelector('#reader');
const games=document.querySelector('#feed');
const more=document.querySelector('#more');
const scores=document.querySelector('#scores');
const topics=Array.from(document.querySelectorAll('template[id]'), t=>t.id);
function route(){
  const id=location.hash.slice(1);
  if(topics.includes(id)){
    reader.replaceChildren(document.getElementById(id).content.cloneNode(true));
    reader.querySelector('h2').id='storytitle';
    dialog.showModal();
    if(id==="lebron") equalMinutes();
    dialog.scrollTop=0;
    return;
  }
  if(dialog.open) dialog.close();
  if(/^game-\d+$/.test(id)){
    const game=document.getElementById(id);
    if(game){game.hidden=false;game.open=true;game.scrollIntoView();}
  }
}
dialog.onclose=()=>{
  if(topics.includes(location.hash.slice(1))) history.replaceState(null,'',location.pathname+location.search);
};
window.addEventListener('hashchange',route);
route();

function add(parent,tag,content,href){
  const node=document.createElement(tag);
  node.textContent=content;
  if(href) node.href=href;
  parent.append(node);
  return node;
}
const format=date=>new Date(date+'T12:00Z').toLocaleDateString('en-US',
  {month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});

function render(items){
  if(!items.length) throw Error('no games');
  games.replaceChildren();
  scores.replaceChildren();
  const slate=items.filter(g=>g.date===items[0].date);
  add(scores,'strong','Final · '+format(items[0].date));
  for(const g of slate){
    const link=add(scores,'a','','#game-'+g.id);
    for(const [team,points] of g.teams){
      const line=add(link,'span','');
      const logo=add(line,'img','');
      logo.alt='';
      logo.onerror=()=>logo.style.visibility='hidden';
      logo.src='https://a.espncdn.com/i/teamlogos/nba/500/'+encodeURIComponent(team.toLowerCase())+'.png';
      add(line,'span',team);
      add(line,'b',points);
    }
    link.onclick=()=>{if(location.hash===link.hash) route();};
  }
  for(const g of items){
    if(!/^\d+$/.test(g.id))continue;
    const row=add(games,'details','');
    row.id='game-'+g.id;
    const title=add(row,'summary','');
    add(title,'span',format(g.date)+'  /  '+g.teams.map(t=>t[0]+' '+t[1]).join('   ·   ')).className='stamp';
    add(title,'span',g.headline);
    if(g.analysis){
      add(row,'p','AI analysis · '+g.analysis);
    }
    add(row,'p',g.body[0]);
    const table=add(row,'table','');
    const head=add(table,'tr','');
    for(const h of ['Team','2PT pts','3PT pts','FT pts','eFG%'])add(head,'th',h);
    for(const t of g.teams){
      const line=add(table,'tr','');
      for(const cell of [t[0],...t.slice(2)]) add(line,'td',cell);
    }
    for(const p of g.body.slice(1))add(row,'p',p);
    if(g.current){add(row,"p",g.current).className="insight";add(row,"a","Current rankings","nba.html#current");}
    add(row,'a','ESPN box score','https://www.espn.com/nba/boxscore/_/gameId/'+g.id);
    if(g.recap)add(row,'a',g.recap+' recap','https://www.espn.com/nba/recap?gameId='+g.id);
    if(g.related?.startsWith('https://www.cbssports.com/nba/news/'))add(row,'a','CBS Sports',g.related);
    add(row,'a','Compare players','nba.html#players');
  }
  showHighlights(items);
  let count=Math.max(slate.length,8,items.findIndex(g=>'#game-'+g.id===location.hash)+1);
  function show(){
    [...games.children].forEach((row,i)=>row.hidden=i>=count);
    more.hidden=count>=games.children.length;
  }
  show();
  more.onclick=()=>{count+=8;show();};
  if(location.hash.startsWith('#game-'))route();
}
// Before launch, feature only public box scores. Never embed scheduled copy.
async function showHighlights(items){
  const lead=document.getElementById('spotlight');
  if(!lead) return;
  const aside=document.querySelector('.front aside');
  const base=location.hostname==='talldata.github.io'
    ? 'https://raw.githubusercontent.com/TallData/NBA-Stats/gh-pages/' : '';
  for(const url of new Set([base+'players.json','players.json'])){
    try{
      const response=await fetch(url,{signal:AbortSignal.timeout(6000)});
      if(!response.ok) continue;
      const data=await response.json();
      if(data.through!==items[0].date) continue;
      const picks=[];
      // Match the most recent appearance to its exact final. Skip stale or traded stints.
      for(const id of ['5041939','3112335','3032977']){
        const p=data.players[id];
        if(!p?.log.length) continue;
        const [date,pts,reb,ast,opp]=p.log.at(-1);
        const g=items.find(g=>g.date===date && g.teams.some(t=>t[0]===p.team)
          && g.teams.some(t=>t[0]===opp));
        if(!g) continue;
        const [a,b]=g.teams;
        const title=p.name.replace('Jokic','Jokić')+' puts up '+pts+' points and '+
          (ast>=reb?ast+' assists':reb+' rebounds')+' against '+({PHX:'Phoenix',MIN:'Minnesota',CHA:'Charlotte'}[opp]||opp);
        picks.push({id,title,date,g,line:a[0]+' '+a[1]+' · '+b[0]+' '+b[1],
          stats:pts+' PTS   /   '+reb+' REB   /   '+ast+' AST'});
      }
      if(!picks.length) return;
      const [first,...others]=picks;
      const link=document.createElement('a');
      link.href='#game-'+first.g.id;
      add(link,'div','Game spotlight · '+format(first.date)).className='eyebrow';
      add(link,'h1',first.title);
      add(link,'p',first.line);
      const photo=add(link,'img','');
      photo.alt='';
      photo.referrerPolicy='no-referrer';
      photo.onerror=()=>photo.remove();
      photo.src='https://a.espncdn.com/i/headshots/nba/players/full/'+first.id+'.png';
      add(link,'div',first.stats).className='statline';
      add(link,'span','Read game notes →');
      lead.classList.add('featured');
      lead.replaceChildren(link);
      const marker=aside.querySelector('h2');
      marker.textContent='More to explore';
      for(const pick of others.reverse()){
        const story=document.createElement('a');
        story.className='story';
        story.href='#game-'+pick.g.id;
        add(story,'div',format(pick.date)+' · '+pick.line).className='eyebrow';
        add(story,'h3',pick.title);
        marker.after(story);
      }
      return;
    }catch{ /* Keep the static research introduction when data is unavailable. */ }
  }
}

async function loadFeed(){
  // Pages builds can skip GITHUB_TOKEN commits. Read the current data branch directly.
  const paths=['games.json'];
  if(location.hostname==='talldata.github.io')
    paths.unshift('https://raw.githubusercontent.com/TallData/NBA-Stats/gh-pages/games.json');
  for(const url of paths){
    try{
      const response=await fetch(url,{signal:AbortSignal.timeout(6000)});
      if(response.ok){render(await response.json());return;}
    }catch{}
  }
  games.textContent='Game notes are unavailable right now. Try again later.';
}
loadFeed();

function equalMinutes(){
  const get=id=>reader.querySelector('#'+id);
  const slider=get('minutes'), clock=get('clock'), play=get('playMinutes');
  const teams=[
    ['CLE',3026,[2251,747,347],'#8b2446'],
    ['LAL',2316,[1698,684,261],'#543498']
  ];
  const rows=[];
  ['Points','Assists','Turnovers'].forEach((name,i)=>{
    const heading=document.createElement('strong');
    heading.style.cssText='display:block;margin-top:14px';
    heading.textContent=name;
    get('bars').append(heading);
    const maxRate=Math.max(...teams.map(t=>t[2][i]/t[1]));
    for(const [team,minutes,totals,color] of teams){
      const row=document.createElement('div');
      row.innerHTML='<span></span><div style="background:#dde5e3;margin-bottom:6px"><div style="height:9px"></div></div>';
      get('bars').append(row);
      const bar=row.lastChild.firstChild;
      rows.push(m=>{
        const amount=totals[i]*m/minutes;
        const state=m===minutes?'observed':m>minutes?'projected':'estimated';
        row.firstChild.textContent=team+' · '+Math.round(amount).toLocaleString('en-US')+' · '+state;
        bar.style.width=100*amount/(3026*maxRate)+'%';
        const edge=100*minutes/m+'%';
        bar.style.background=m<=minutes?color:
          'linear-gradient(to right,'+color+' '+edge+',transparent '+edge+'),repeating-linear-gradient(45deg,'+color+' 0 3px,transparent 3px 6px)';
      });
    }
  });
  let frame;
  function draw(m){
    slider.value=m;
    clock.textContent=m.toLocaleString('en-US');
    rows.forEach(update=>update(m));
  }
  function stop(){
    cancelAnimationFrame(frame);
    frame=null;
    play.textContent='Play';
  }
  play.onclick=()=>{
    if(frame){stop();play.textContent='Resume';return;}
    const from=play.textContent==='Resume'?Number(slider.value):0;
    const start=performance.now();
    function step(now){
      if(!dialog.open || !slider.isConnected) return stop();
      const m=Math.min(3026,from+Math.round((now-start)*3026/8000));
      draw(m);
      if(m===3026) stop();
      else frame=requestAnimationFrame(step);
    }
    play.textContent='Pause';
    frame=requestAnimationFrame(step);
  };
  slider.oninput=()=>{stop();draw(+slider.value)};
  get('matchMinutes').onclick=()=>{stop();draw(2316)};
  draw(2316);
}

// Keep the archive in reading order, including when scripting or motion is off.
function storyRail(rail) {
  if (!rail || !rail.children.length) return;
  const heading=document.getElementById('archive');
  const controls=add(heading,'span','');
  controls.className='rail-controls';
  const count=add(controls,'span','');
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  let paused=motion.matches;
  const prev=add(controls,'button','←');
  const toggle=add(controls,'button',paused?'Play':'Pause');
  const next=add(controls,'button','→');
  prev.setAttribute('aria-label','Previous story');
  next.setAttribute('aria-label','Next story');
  rail.setAttribute('aria-label','More from TallData');
  rail.setAttribute('role','region');
  const step=()=>rail.children[1]?.offsetLeft-rail.children[0].offsetLeft || rail.clientWidth;
  function update(){
    controls.hidden=rail.scrollWidth<=rail.clientWidth+1;
    const first=Math.round(rail.scrollLeft/step())+1;
    const last=Math.min(rail.children.length,first+Math.round(rail.clientWidth/step())-1);
    count.textContent=(first===last?first:first+'–'+last)+' / '+rail.children.length;
  }
  function move(direction){
    const limit=rail.scrollWidth-rail.clientWidth;
    let left=rail.scrollLeft+direction*step();
    if(direction>0 && rail.scrollLeft>=limit-2) left=0;
    if(direction<0 && rail.scrollLeft<=2) left=limit;
    rail.scrollTo({left,behavior:motion.matches?'instant':'smooth'});
  }
  function pause(value){
    paused=value;
    toggle.textContent=paused?'Play':'Pause';
  }
  prev.onclick=()=>{pause(true);move(-1)};
  next.onclick=()=>{pause(true);move(1)};
  toggle.onclick=()=>pause(!paused);
  motion.addEventListener('change',()=>pause(motion.matches));
  rail.addEventListener('pointerdown',()=>pause(true));
  rail.addEventListener('scroll',update,{passive:true});
  new ResizeObserver(update).observe(rail);
  update();
  setInterval(()=>{
    const rect=rail.getBoundingClientRect();
    if(!paused && !controls.hidden && !document.hidden && !dialog.open &&
       rect.top<innerHeight-60 && rect.bottom>60 && !rail.matches(':hover,:focus-within') &&
       !heading.matches(':hover') && !controls.matches(':has(:focus-visible)')) move(1);
  },6000);
}
storyRail(document.querySelector('.archive'));
