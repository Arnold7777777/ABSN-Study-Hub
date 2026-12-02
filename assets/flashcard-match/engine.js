const $=id=>document.getElementById(id);
const escapeText=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const courseSources={'course:fuller-vitals':'Supplied lecture: vital-sign table, screenshot 3','course:fuller-pain':'Supplied lecture: pain assessment tools, screenshot 22'};
function sourceMarkup(url,label='Source'){return !url?'':Object.hasOwn(courseSources,url)?'<span class="course-source">'+escapeText(courseSources[url])+'</span>':'<a target="_blank" rel="noopener" href="'+escapeText(url)+'">'+escapeText(label)+'</a>';}
function shuffle(items){const a=[...items];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function makeBoards(items){
 const buckets=new Map();for(const p of shuffle(items)){if(!buckets.has(p.a))buckets.set(p.a,[]);buckets.get(p.a).push(p);}
 const boards=[];while([...buckets.values()].some(a=>a.length)){
  const choices=shuffle([...buckets.values()].filter(a=>a.length)).sort((a,b)=>b.length-a.length).slice(0,$('topics').dataset.roundSize || 6);
  boards.push(shuffle(choices.map(a=>a.pop())));
 }return boards;
}
const sessions={};let topic=Object.hasOwn(TOPICS,location.hash.slice(1))?location.hash.slice(1):Object.keys(TOPICS)[0];
const current=()=>sessions[topic];const currentPairs=()=>current().boards[current().board]||[];
const clockNow=()=>performance.now();
function newSession(items,review=false){return {boards:makeBoards(items),board:0,total:items.length,selected:null,matched:new Set(),mistakes:new Set(),assisted:new Set(),results:[],complete:false,review,rounds:[],feedback:{kind:'',title:'',body:''}};}
function prep(s){s.tiles=shuffle(s.boards[s.board].flatMap(p=>[{id:p.id,side:'left'},{id:p.id,side:'right'}]));s.running=false;s.started=false;s.elapsed=0;s.penalty=0;s.selected=null;s.roundRecorded=false;s.feedback={kind:'',title:'',body:''};}
function begin(key,items,review=false){sessions[key]=newSession(items||TOPICS[key].pairs,review);prep(sessions[key]);}
const firstTry=s=>s.results.filter(r=>r.firstTry).length;
const boardDone=()=>currentPairs().every(p=>current().matched.has(p.id));
function elapsed(s=current()){return s.elapsed+(s.running?clockNow()-s.tick:0)+s.penalty*1000;}
function pauseClock(s=current()){if(s.running){s.elapsed+=clockNow()-s.tick;s.running=false;}}
function feedback(kind,title,body=''){current().feedback={kind,title,body};}
function startRound(){const s=current();if(s.complete||boardDone())return;s.started=true;s.running=true;s.tick=clockNow();render();$('tiles').querySelector('button:not(:disabled)')?.focus();}
function pauseRound(){const s=current();if(!s.started||boardDone())return;if(s.running)pauseClock(s);else{s.running=true;s.tick=clockNow();}render();}
function choose(side,id){
 const s=current();if(s.complete||!s.running||s.matched.has(id))return;
 if(!['left','right'].includes(side)||!currentPairs().some(p=>p.id===id))throw Error('Choose a visible tile.');
 if(!s.selected){s.selected={side,id};render();return;}
 if(s.selected.id===id&&s.selected.side===side){s.selected=null;render();return;}
 const one=s.selected,two={side,id};s.selected=null;
 if(one.id===two.id&&one.side!==two.side){
  const p=currentPairs().find(p=>p.id===id);s.matched.add(id);s.results.push({id,firstTry:!s.mistakes.has(id)&&!s.assisted.has(id)});
  feedback('good','Matched.');
  if(boardDone()){
   pauseClock(s);s.rounds.push({seconds:elapsed(s)/1000,pairs:currentPairs().length,penalties:s.penalty,helped:currentPairs().some(p=>s.assisted.has(p.id))});s.roundRecorded=true;
   feedback('good','Round cleared in '+(elapsed(s)/1000).toFixed(1)+' seconds.',s.penalty?s.penalty+' second'+(s.penalty===1?'':'s')+' added for incorrect matches.':'No time penalties.');
  }
 }else{s.mistakes.add(one.id);s.mistakes.add(two.id);s.penalty++;feedback('wrong','Not a match. +1 second','Choose a matching question and answer.');}
 render();
}
function nextBoard(){const s=current();if(s.complete||!boardDone())return;if(s.board===s.boards.length-1){s.complete=true;render();$('completeTitle').focus();return;}s.board++;prep(s);render();$('start').focus();}
function hint(){const s=current();if(!s.running||boardDone())return;const p=currentPairs().find(p=>p.id===s.selected?.id)||currentPairs().find(p=>!s.matched.has(p.id));if(!p)return;s.assisted.add(p.id);s.selected={side:'left',id:p.id};feedback('hint','Hint',p.hint);render();}
function reviewMissed(){const ids=current().results.filter(r=>!r.firstTry).map(r=>r.id);if(ids.length){begin(topic,TOPICS[topic].pairs.filter(p=>ids.includes(p.id)),true);render();}}
function selectTopic(key,updateHash=true){if(!Object.hasOwn(TOPICS,key))throw Error('Unknown game.');if(current())pauseClock();topic=key;if(!sessions[key])begin(key);if(updateHash&&location.hash!=='#'+key)history.replaceState(null,'','#'+key);render();}
function card(tile){
 const p=currentPairs().find(p=>p.id===tile.id),s=current(),done=s.matched.has(p.id),selected=s.selected?.id===p.id&&s.selected?.side===tile.side;
 const b=document.createElement('button');b.type='button';b.className='match-card'+(done?' matched':'')+(selected?' selected':'');b.dataset.card=tile.side+'-'+p.id;b.dataset.id=p.id;b.dataset.side=tile.side;b.disabled=done||!s.running;
 const copy=tile.side==='left'?p.q:p.a;b.setAttribute('aria-label',copy);b.setAttribute('aria-pressed',String(selected));if(done)b.setAttribute('aria-hidden','true');b.innerHTML='<span class="card-copy">'+escapeText(copy)+'</span>';b.onclick=()=>choose(tile.side,p.id);return b;
}
function render(){
 const oldFocus=document.activeElement?.dataset.card,oldTopic=document.activeElement?.dataset.topic,t=TOPICS[topic],s=current(),done=boardDone();
 if ($('match-course')) {
  const picker=$('match-course'), modules=$('match-module'), entries=Object.entries(TOPICS);
  const activeCourse=topic.split('-')[0];
  if (!picker.options.length) {
   const courses=[...new Set(entries.map(([key])=>key.split('-')[0]))];
   const links=courses.map(key=>new Option('NUR '+key.slice(3),key));
   picker.replaceChildren(...links);
  }
  picker.value=activeCourse;
  modules.replaceChildren(...entries.filter(([key])=>key.startsWith(activeCourse+'-')).map(([key,item])=>new Option(item.short,key)));
  modules.value=topic;
  $('module-game-lab').href='../../game-nursing-game-lab.html?course='+activeCourse+'&module='+Number(topic.split('-m')[1]);
  picker.onchange=()=>selectTopic(entries.find(([key])=>key.startsWith(picker.value+'-'))[0]);
  modules.onchange=()=>selectTopic(modules.value);
 } else {
  $('topics').replaceChildren();for(const [key,v]of Object.entries(TOPICS)){const b=document.createElement('button');b.type='button';b.dataset.topic=key;b.setAttribute('aria-pressed',String(topic===key));b.textContent=v.short;b.onclick=()=>selectTopic(key);$('topics').append(b);}
 }
 $('title').textContent=t.title;$('lead').textContent=t.lead;$('badge').textContent=currentPairs().length+' PAIRS';
 $('count').textContent=s.results.length+' / '+s.total;$('first').textContent=firstTry(s)+' first try';$('pass').textContent=s.review?'RETRY':'MATCH';
 $('bar').style.width=100*s.results.length/s.total+'%';$('progress').setAttribute('aria-valuenow',String(s.results.length));$('progress').setAttribute('aria-valuemax',String(s.total));
 $('boardNumber').textContent='Round '+(s.board+1)+' of '+s.boards.length;$('game').hidden=s.complete;$('completed').hidden=!s.complete;
 $('tiles').hidden=!s.running||done;$('tiles').replaceChildren(...s.tiles.map(card));$('startPanel').hidden=s.running||done;$('startHeading').textContent=s.started?'Round paused':'Ready to match?';$('start').textContent=s.started?'Resume round':'Start round';
 $('timerValue').textContent=(elapsed(s)/1000).toFixed(1)+'s';$('pause').hidden=!s.started||done;$('pause').textContent=s.running?'Pause':'Resume';
 $('boardInstruction').textContent=done?'All pairs cleared.':s.selected?'Select its matching tile.':'Tap any two matching tiles.';
 $('next').disabled=!done;$('next').textContent=s.board===s.boards.length-1?'See results':'Next round';$('hint').disabled=!s.running||done;$('clear').disabled=!s.selected;
 const f=s.feedback;$('feedback').hidden=!f.title;$('feedback').className='feedback '+f.kind;$('feedback').innerHTML='<h2>'+escapeText(f.title)+'</h2><p>'+escapeText(f.body)+'</p>';
 $('note').textContent=t.note;$('sources').innerHTML=t.sources.map(([label,url])=>sourceMarkup(url,label)).join(' · ');
 if(s.complete){
  const missed=s.results.filter(r=>!r.firstTry);$('completeTitle').textContent=s.review?'Retry complete':'All rounds complete';$('resultCount').textContent=firstTry(s)+' / '+s.total;$('resultDescription').textContent='pairs matched on the first try without help.';
  $('resultNote').textContent=s.rounds.reduce((a,r)=>a+r.seconds,0).toFixed(1)+' seconds across '+s.rounds.length+' rounds, including time penalties.';$('retry').hidden=!missed.length;$('retry').textContent='Retry '+missed.length+' missed or helped pairs';
  $('misses').innerHTML=missed.map(r=>{const p=t.pairs.find(p=>p.id===r.id);return '<article class="review-item"><p>'+escapeText(p.q)+'</p><strong>'+escapeText(p.a)+'</strong><p class="sub">'+escapeText(p.why)+'</p></article>';}).join('');
 }
 if(oldFocus){const b=[...$('tiles').children].find(b=>b.dataset.card===oldFocus&&!b.disabled);(b||$('tiles').querySelector('button:not(:disabled)')||(done?$('next'):$('start'))).focus({preventScroll:true});}
 else if(oldTopic)[...$('topics').children].find(b=>b.dataset.topic===oldTopic)?.focus({preventScroll:true});
}
function openStudy(){
 const t=TOPICS[topic];pauseClock();for(const p of currentPairs())if(!current().matched.has(p.id))current().assisted.add(p.id);render();$('studyTitle').textContent=t.title+' · answer guide';$('studyNote').textContent=t.note;$('studyReference').innerHTML=t.guideHtml||'';
 $('studyCards').innerHTML=t.pairs.map(p=>'<article class="review-item"><p>'+escapeText(p.q)+'</p><strong>'+escapeText(p.a)+'</strong><p class="sub">'+escapeText(p.why)+'</p>'+sourceMarkup(p.source)+'</article>').join('');$('study').showModal();
}
function readState(){const s=current();return {game:topic,title:TOPICS[topic].title,completed:s.complete,review:s.review,running:s.running,board:s.board+1,boards:s.boards.length,matched:s.results.length,total:s.total,firstTry:firstTry(s),seconds:Number((elapsed(s)/1000).toFixed(1)),penalties:s.penalty,tiles:s.tiles.map(x=>({...x,text:currentPairs().find(p=>p.id===x.id)[x.side==='left'?'q':'a'],matched:s.matched.has(x.id)})),feedback:s.feedback};}
// Wiring stays after this marker so the independent logic checks can load the engine.
$('hint').onclick=hint;$('clear').onclick=()=>{current().selected=null;render();};$('start').onclick=startRound;$('pause').onclick=pauseRound;$('next').onclick=nextBoard;$('retry').onclick=reviewMissed;
$('restart').onclick=()=>{pauseClock();begin(topic);render();};$('playAgain').onclick=()=>{begin(topic);render();};$('guide').onclick=openStudy;$('closeStudy').onclick=()=>$('study').close();
window.addEventListener('hashchange',()=>{if(Object.hasOwn(TOPICS,location.hash.slice(1)))selectTopic(location.hash.slice(1),false);});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&current()?.running){pauseClock();render();}});
setInterval(()=>{if(current()?.running)$('timerValue').textContent=(elapsed()/1000).toFixed(1)+'s';},100);
begin(topic);selectTopic(topic,false);
if(document.modelContext?.registerTool){
 const life=new AbortController();const register=t=>{try{Promise.resolve(document.modelContext.registerTool(t,{signal:life.signal})).catch(()=>{});}catch{}};
 register({name:'get_matching_game_state',title:'Read matching game',description:'Read the visible mixed tile board, timer, feedback and score.',inputSchema:{type:'object',properties:{},additionalProperties:false},annotations:{readOnlyHint:true,untrustedContentHint:false},execute:()=>readState()});
 register({name:'start_matching_game',title:'Open a matching game',description:'Choose a topic and start or resume its current round; optionally reset.',inputSchema:{type:'object',properties:{game:{type:'string',enum:Object.keys(TOPICS)},reset:{type:'boolean'}},required:['game'],additionalProperties:false},annotations:{readOnlyHint:false,untrustedContentHint:false},execute:i=>{if(!i||!Object.hasOwn(TOPICS,i.game)||('reset'in i&&typeof i.reset!=='boolean'))throw Error('Choose a supported game.');if(i.reset)begin(i.game);selectTopic(i.game);startRound();return readState();}});
 register({name:'match_cards',title:'Match two cards',description:'Attempt a match using one question id and one answer id; incorrect pairs add one second.',inputSchema:{type:'object',properties:{clue_id:{type:'string'},answer_id:{type:'string'}},required:['clue_id','answer_id'],additionalProperties:false},annotations:{readOnlyHint:false,untrustedContentHint:false},execute:i=>{const s=current(),ids=currentPairs().map(p=>p.id);if(!i||!s.running||!ids.includes(i.clue_id)||!ids.includes(i.answer_id)||s.matched.has(i.clue_id)||s.matched.has(i.answer_id))throw Error('Both tiles must be visible and unmatched.');s.selected=null;choose('left',i.clue_id);choose('right',i.answer_id);return readState();}});
 register({name:'advance_matching_board',title:'Continue matching game',description:'Advance after clearing the current round.',inputSchema:{type:'object',properties:{},additionalProperties:false},annotations:{readOnlyHint:false,untrustedContentHint:false},execute:()=>{if(current().complete||!boardDone())throw Error('Clear this round first.');nextBoard();return readState();}});
 window.addEventListener('pagehide',()=>life.abort(),{once:true});
}
