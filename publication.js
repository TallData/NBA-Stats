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
    dialog.scrollTop=0;
    return;
  }
  if(dialog.open) dialog.close();
  if(/^game-\d+$/.test(id)){
    const game=document.getElementById(id);
    if(game){game.open=true;game.scrollIntoView();}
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
  add(scores,'strong','Final · '+format(items[0].date));
  for(const g of items.filter(g=>g.date===items[0].date)){
    const [a,b]=g.teams;
    const link=add(scores,'a','','#game-'+g.id);
    add(link,'b',a[0]+' '+a[1]);
    add(link,'span',b[0]+' '+b[1]);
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
  let count=Math.max(scores.children.length-1,8,items.findIndex(g=>'#game-'+g.id===location.hash)+1);
  function show(){
    [...games.children].forEach((row,i)=>row.hidden=i>=count);
    more.hidden=count>=games.children.length;
  }
  show();
  more.onclick=()=>{count+=8;show();};
  if(location.hash.startsWith('#game-'))route();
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
