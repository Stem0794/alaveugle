const app=document.querySelector('#app'), KEY='aveugle-2027-v3';
let corpus, current, index, selected=100, session=null, page=0, animating=false;
let playable=[];
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const shuffle=a=>{let b=[...a];for(let i=b.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[b[i],b[j]]=[b[j],b[i]]}return b};
const save=()=>localStorage.setItem(KEY,JSON.stringify(session));
const person=id=>corpus.candidates.find(c=>c.id===id);
const link=m=>'<a href="'+E(m.url)+'" target="_blank" rel="noopener noreferrer">Lire le passage source</a>';
const GLOSSARY=[
 [/\bZAN\b/i,'ZAN (zéro artificialisation nette)','Objectif de limiter la transformation d’espaces naturels ou agricoles en sols urbanisés.'],
 [/\bDPE\b/i,'DPE (diagnostic de performance énergétique)','Classe un logement selon sa consommation d’énergie et ses émissions de gaz à effet de serre.'],
 [/\b(?:loi|quotas?) SRU\b/i,'Loi SRU','Impose notamment à certaines communes une proportion minimale de logements sociaux.'],
 [/\b49[.,]3\b/,'Article 49.3','Permet au gouvernement d’engager sa responsabilité pour faire adopter un texte sans vote, sauf si une motion de censure est adoptée.'],
 [/motion de censure constructive/i,'Motion de censure constructive','Renversement d’un gouvernement qui s’accompagne de la désignation d’un successeur.'],
 [/\bdécote\b/i,'Décote','Réduction du montant d’une pension quand certaines conditions de retraite ne sont pas remplies.'],
 [/retraite par capitalisation|pilier de capitalisation/i,'Retraite par capitalisation','Des cotisations sont investies et constituent un capital destiné à financer la retraite de la personne.'],
 [/retraite par répartition|système par répartition/i,'Retraite par répartition','Les cotisations des actifs servent à financer les pensions versées actuellement.'],
 [/\bniches fiscales\b/i,'Niches fiscales','Règles qui réduisent l’impôt dû dans certaines situations.'],
 [/\bCSG\b/,'CSG (contribution sociale généralisée)','Prélèvement sur plusieurs types de revenus qui contribue au financement de la protection sociale.'],
 [/droit opposable/i,'Droit opposable','Droit qu’une personne peut faire valoir devant une autorité ou un juge si l’administration ne le respecte pas.'],
 [/principe de faveur/i,'Principe de faveur','Règle qui privilégie la disposition la plus favorable au salarié lorsque plusieurs normes de travail s’appliquent.'],
 [/bail réel solidaire/i,'Bail réel solidaire','Mécanisme d’achat du logement sans achat du terrain, sous conditions, pour réduire le prix d’accès.'],
 [/référendum d’initiative citoyenne|référendum d'initiative citoyenne|\bRIC\b/,'Référendum d’initiative citoyenne','Consultation populaire qui pourrait être déclenchée par des citoyens selon des règles à définir.'],
 [/\bOFB\b/,'OFB (Office français de la biodiversité)','Établissement public chargé notamment de la protection de la biodiversité et de la police de l’environnement.'],
 [/Commission nationale du débat public|\bCNDP\b/,'Commission nationale du débat public','Autorité qui organise ou garantit la participation du public à certains grands projets.'],
 [/\bpeine plancher|peines? automatiques/i,'Peine plancher','Peine minimale prévue pour certaines infractions, avec des modalités fixées par la loi.'],
 [/\bETI\b/,'ETI','Entreprise de taille intermédiaire, entre une PME et une grande entreprise.'],
 [/\bGES\b/,'Gaz à effet de serre','Gaz qui contribuent au réchauffement climatique, comme le dioxyde de carbone.'],
 [/\bCSE\b/,'Comité social et économique','Instance qui représente les salariés dans une entreprise.'],
 [/\bEHPAD\b/,'EHPAD','Établissement d’hébergement pour personnes âgées dépendantes.'],
 [/\bAESH\b/,'AESH','Personnes qui accompagnent les élèves en situation de handicap à l’école.'],
 [/\bAME\b/,'Aide médicale de l’État','Dispositif de soins sous conditions pour certaines personnes étrangères en situation irrégulière.'],
 [/\bPMA\b/,'PMA','Assistance médicale à la procréation.'],
 [/\bSNU\b/,'Service national universel','Dispositif d’engagement civique destiné aux jeunes.'],
 [/\bSCOT\b/,'Schéma de cohérence territoriale','Document qui fixe des orientations d’aménagement pour un ensemble de communes.'],
 [/\bPLU\b/,'Plan local d’urbanisme','Document qui organise l’utilisation des sols à l’échelle d’une commune ou d’un groupement de communes.'],
 [/\bgéoénergie\b/i,'Géoénergie','Chaleur ou fraîcheur du sous-sol utilisée pour les bâtiments.'],
 [/\bSCAF\b/,'SCAF','Projet européen de système de combat aérien futur.'],
];
function glossaryFor(m){return GLOSSARY.filter(([test])=>test.test(m.title)).slice(0,2).map(([,name,meaning])=>'<details class="term"><summary>Comprendre : '+E(name)+'</summary><p>'+E(meaning)+'</p></details>').join('')}
function variedCards(rows,count){
 const themes=new Map();for(const m of shuffle(rows)){if(!themes.has(m.theme))themes.set(m.theme,[]);themes.get(m.theme).push(m)}
 const groups=shuffle([...themes.values()]),out=[];
 while(out.length<count&&groups.some(g=>g.length))for(const g of shuffle(groups))if(g.length&&out.length<count)out.push(g.pop());
 return out;
}
function start(){
 const target=selected==='all'?playable.length:selected;
 const byAuthor=new Map();for(const m of playable){if(!byAuthor.has(m.candidateId))byAuthor.set(m.candidateId,[]);byAuthor.get(m.candidateId).push(m)}
 let pool;
 if(selected==='all')pool=shuffle([...byAuthor.keys()]);
 else{
  const number={50:6,100:10,250:20,500:20}[selected]||6;
  const minimum=Math.ceil(target/number);
  pool=shuffle([...byAuthor.keys()].filter(id=>byAuthor.get(id).length>=minimum)).slice(0,number);
 }
 const quota=selected==='all'?Infinity:Math.ceil(target/pool.length),groups=pool.map(id=>variedCards(byAuthor.get(id),quota)),ids=[];
 while(ids.length<target&&groups.some(g=>g.length))for(const g of shuffle(groups))if(g.length&&ids.length<target)ids.push(g.pop().id);
 session={ids,answers:[],mode:selected,pool:pool.length};save();render();
}
function home(){session=null;localStorage.removeItem(KEY);history.replaceState(null,'',location.pathname);render()}
function vote(v){if(!session||session.answers.length>=session.ids.length)return;session.answers.push(v);save();animating=false;render();window.scrollTo({top:0,behavior:'smooth'})}
function animateVote(v){
 if(animating||!session||session.answers.length>=session.ids.length)return;
 if(v==='skip'){vote(v);return}
 const card=document.querySelector('.measure'), origin=session;
 if(!card){vote(v);return}
 animating=true;card.classList.remove('dragging','toward-yes','toward-no');card.classList.add('leaving',v==='yes'?'toward-yes':'toward-no');
 card.style.transform='translate3d('+(v==='yes'?'130vw':'-130vw')+', 25px, 0) rotate('+(v==='yes'?'20deg':'-20deg')+')';
 card.style.opacity='0';
 setTimeout(()=>{if(session===origin)vote(v);else animating=false},window.matchMedia('(prefers-reduced-motion: reduce)').matches?0:230);
}
function undo(){if(animating||!session?.answers.length)return;session.answers.pop();save();render()}
function enableSwipe(card){
 let pointer=null, startX=0, startY=0, startTime=0, dragging=false;
 const reset=()=>{card.classList.remove('dragging','toward-yes','toward-no');card.style.transform='';card.style.opacity='';card.style.setProperty('--swipe-strength','0')};
 card.addEventListener('pointerdown',e=>{
  if(animating||e.button!==0||pointer!==null)return;
  pointer=e.pointerId;startX=e.clientX;startY=e.clientY;startTime=performance.now();dragging=false;
  card.setPointerCapture(e.pointerId);
 });
 card.addEventListener('pointermove',e=>{
  if(e.pointerId!==pointer||animating)return;
  const dx=e.clientX-startX,dy=e.clientY-startY;
  if(!dragging&&Math.abs(dx)>12&&Math.abs(dx)>Math.abs(dy)*1.2)dragging=true;
  if(!dragging)return;
  card.classList.add('dragging');card.classList.toggle('toward-yes',dx>0);card.classList.toggle('toward-no',dx<0);
  card.style.transform='translate3d('+dx+'px,'+Math.min(35,Math.abs(dx)*.12)+'px,0) rotate('+(dx/24)+'deg)';
  card.style.setProperty('--swipe-strength',String(Math.min(1,Math.abs(dx)/110)));
 });
 card.addEventListener('pointerup',e=>{
  if(e.pointerId!==pointer)return;
  const dx=e.clientX-startX,dy=e.clientY-startY,elapsed=Math.max(1,performance.now()-startTime);
  pointer=null;
  if(dragging&&(Math.abs(dx)>90||Math.abs(dx)>45&&Math.abs(dx)/elapsed>.65)&&Math.abs(dx)>Math.abs(dy)){animateVote(dx>0?'yes':'no')}
  else reset();
  dragging=false;
 });
 card.addEventListener('pointercancel',()=>{pointer=null;dragging=false;reset()});
}
function landing(){
 const archive=corpus.items.length-current.length, active=corpus.candidates.filter(c=>c.currentCount).length;
 app.innerHTML='<section class="hero"><div><div class="eyebrow">Présidentielle française · relevé du '+E(corpus.generated)+'</div><h1>Les idées <em>avant</em> les noms.</h1><p class="lead">Une mesure. Votre avis. Puis la suivante. Les auteurs sont révélés à la fin, avec le détail et le passage source.</p><div class="stats"><div><strong>'+current.length.toLocaleString('fr-FR')+'</strong>lignes actuelles</div><div><strong>'+active+'</strong>candidatures</div><div><strong>'+archive.toLocaleString('fr-FR')+'</strong>archives séparées</div></div></div><div class="setup"><h2>Choisissez votre parcours</h2><p>Les cartes sont brassées et réparties équitablement entre les programmes retenus pour la partie. Répondez « pour », « contre » ou passez.</p><div class="choicegrid more">'+[50,100,250,500,'all'].map(n=>'<button class="choice '+(selected===n?'active':'')+'" data-count="'+n+'">'+(n==='all'?'Tout':n)+'<small>'+(n==='all'?playable.length.toLocaleString('fr-FR')+' cartes':'cartes')+'</small></button>').join('')+'</div><button class="primary" id="start">Commencer à l’aveugle</button><div class="note" id="distribution"></div></div></section><section class="explain"><div><h3>Calcul du résultat</h3>Pour chaque candidat, « pour » divisé par les avis exprimés. Le score d’un parti est la moyenne des scores de ses candidats évalués, chacun comptant autant. Les cartes passées ne comptent pas ; un petit échantillon donne un résultat fragile.</div><div><h3>Portée du corpus</h3>Les propositions des publications 2027 et des projets partiels sont présentées en jeu quand leur libellé est suffisamment clair. Les fragments ambigus restent consultables dans le corpus. Les formulations des cartes peuvent être simplifiées ; le texte d’origine reste accessible après le parcours. Les programmes de 2022 et 2024 sont conservés à part, avec leur date. Une candidature sans mesure relevée reste dans l’inventaire.</div></section><div class="landing-actions"><button class="secondary" id="browse">Explorer les mesures et les sources</button></div><p class="method-note">Relevés ouverts de <a href="'+E(corpus.credits[0].url)+'" target="_blank">Ratio 2027</a> (27 novembre), <a href="'+E(corpus.credits[1].url)+'" target="_blank">Swipe Your President</a> (25 novembre) et <a href="'+E(corpus.credits[2].url)+'" target="_blank">PresiTracker2027</a> (28 novembre), Licence Ouverte 2.0, complétés par des publications officielles liées aux cartes. Les titres longs ont été restaurés à partir du texte intégral lorsqu’il était disponible. Révision des cartes en cours : '+current.filter(m=>m.cardReview==='source-unreviewed').length.toLocaleString('fr-FR')+' libellés sont encore repris tels quels de leur relevé, y compris des termes techniques ou une tonalité reconnaissable. Aucune paraphrase ne doit être prise pour une citation. Les doublons stricts restent visibles dans le catalogue mais ne sont présentés qu’une fois en jeu. Ce relevé daté ne garantit pas l’exhaustivité ni la validité permanente des positions.</p>';
 document.querySelector('#distribution').textContent=selected==='all'?'Parcours intégral : toutes les mesures distinctes, donc davantage de cartes pour les programmes les plus longs. Les scores sont d’abord calculés par candidat, puis regroupés par parti.':({50:'6 programmes, 8 à 9 cartes chacun.',100:'10 programmes, 10 cartes chacun.',250:'20 programmes, 12 à 13 cartes chacun.',500:'20 programmes, 25 cartes chacun.'}[selected]+' Les programmes sont tirés au sort parmi ceux ayant assez de mesures ; une nouvelle partie peut en comparer d’autres.');
 document.querySelectorAll('[data-count]').forEach(b=>b.onclick=()=>{selected=b.dataset.count==='all'?'all':+b.dataset.count;landing()});
 document.querySelector('#start').onclick=start;document.querySelector('#browse').onclick=()=>{location.hash='corpus'};
}
function game(){
 const n=session.answers.length,total=session.ids.length,m=index.get(session.ids[n]);
 app.innerHTML='<div class="game"><div class="gamehead"><span>À L’AVEUGLE</span><span>'+(n+1)+' / '+total.toLocaleString('fr-FR')+'</span></div><div class="progress" role="progressbar" aria-valuenow="'+n+'" aria-valuemax="'+total+'"><b style="width:'+(100*n/total)+'%"></b></div><div class="card-stack"><div class="card-under" aria-hidden="true"></div><article class="measure" aria-label="Mesure à évaluer. Glissez à droite pour être pour, à gauche pour être contre."><div class="swipe-stamp stamp-no" aria-hidden="true">CONTRE</div><div class="swipe-stamp stamp-yes" aria-hidden="true">POUR</div><div class="tag">'+E(m.theme)+' · Proposition</div><h2 class="'+((m.cardTitle||m.title).length>170?'long-title':'')+'">'+E(m.cardTitle||m.title)+'</h2><div class="card-foot">'+glossaryFor(m)+'<div class="small">L’auteur et le passage source seront révélés à la fin.</div></div></article></div><div class="swipe-guide"><span>Glissez à gauche · Contre</span><span>Pour · Glissez à droite</span></div><div class="actions"><button class="vote" id="no">Je suis contre</button><button class="vote yes" id="yes">Je suis pour</button></div><div class="subactions"><button class="linkbutton" id="back" '+(n?'':'disabled')+'>Revenir à la précédente</button><button class="linkbutton" id="skip">Passer cette mesure</button></div><p class="tip">Clavier : ← contre · → pour · ↓ passer · progression sauvegardée ici</p></div>';
 enableSwipe(document.querySelector('.measure'));
 document.querySelector('#no').onclick=()=>animateVote('no');document.querySelector('#yes').onclick=()=>animateVote('yes');document.querySelector('#skip').onclick=()=>animateVote('skip');document.querySelector('#back').onclick=undo;
}
function results(){
 const seen=session.ids.map((id,i)=>({...index.get(id),vote:session.answers[i]})), keys=[...new Set(seen.map(m=>m.candidateId))];
 const candidates=keys.map(k=>{const a=seen.filter(m=>m.candidateId===k),y=a.filter(m=>m.vote==='yes').length,n=a.filter(m=>m.vote==='no').length;return {k,y,n,s:a.length-y-n,p:y+n?y/(y+n):null,party:person(k)?.party||'Sans étiquette'}}).sort((a,b)=>(b.p??-1)-(a.p??-1)||b.y-a.y);
 const groups=new Map();
 for(const c of candidates){
  // Independent candidacies appear in one separate section, without a shared score.
  const independent=c.party.startsWith('Sans étiquette')||c.party.includes('(projet personnel)');
  const groupKey=independent?'independent':'party:'+c.party;
  if(!groups.has(groupKey))groups.set(groupKey,{name:independent?'Candidatures sans parti':c.party,independent,candidates:[]});
  groups.get(groupKey).candidates.push(c);
 }
 const parties=[...groups.values()].map(g=>{
  const expressed=g.candidates.filter(c=>c.p!==null);
  return {...g,y:g.candidates.reduce((sum,c)=>sum+c.y,0),n:g.candidates.reduce((sum,c)=>sum+c.n,0),s:g.candidates.reduce((sum,c)=>sum+c.s,0),p:!g.independent&&expressed.length?expressed.reduce((sum,c)=>sum+c.p,0)/expressed.length:null};
 }).sort((a,b)=>(b.p??-1)-(a.p??-1)||b.y-a.y);
 const percent=p=>p===null?'—':Math.round(p*100)+' %';
 const ranked=parties.filter(g=>!g.independent),independents=parties.find(g=>g.independent);
 const partyCards=ranked.map((g,i)=>'<div class="party-rank"><span class="party-num">'+String(i+1).padStart(2,'0')+'</span><span class="party-main"><strong>'+E(g.name)+'</strong><small>'+g.y+' pour · '+g.n+' contre · '+g.s+' passées · '+g.candidates.length+' candidat'+(g.candidates.length>1?'s':'')+' évalué'+(g.candidates.length>1?'s':'')+'</small><span class="bar"><i style="width:'+(g.p??0)*100+'%"></i></span></span><span class="party-percent">'+percent(g.p)+'</span></div>').join('');
 const candidateCards=parties.map(g=>'<details class="candidate-group"><summary>'+E(g.name)+' <small>'+g.candidates.length+' candidat'+(g.candidates.length>1?'s':'')+' évalué'+(g.candidates.length>1?'s':'')+'</small></summary><div class="candidate-sublist">'+g.candidates.map(c=>'<div class="candidate-subrow"><div><strong>'+E(person(c.k)?.name||c.k)+'</strong><small>'+c.y+' pour, '+c.n+' contre, '+c.s+' passées · '+(c.y+c.n)+' avis exprimé'+(c.y+c.n===1?'':'s')+'</small></div><span>'+percent(c.p)+'</span></div>').join('')+'</div></details>').join('');
 app.innerHTML='<div class="resultintro"><div class="eyebrow">Parcours terminé · '+session.ids.length.toLocaleString('fr-FR')+' cartes</div><h1>Vos accords par parti.</h1><p>Un score pour chaque parti rencontré, toutes les mesures de ses candidats réunies dans le calcul. Ce n’est pas une intention de vote.</p></div><div class="results"><h2 class="result-section-title">Classement des partis</h2><div>'+partyCards+'</div>'+(independents?'<div class="independent-note"><strong>Candidatures sans parti</strong><p>'+independents.candidates.length+' candidature'+(independents.candidates.length>1?'s':'')+' indépendante'+(independents.candidates.length>1?'s':'')+' évaluée'+(independents.candidates.length>1?'s':'')+'. Leurs résultats individuels sont plus bas ; elles ne forment pas un parti commun.</p></div>':'')+'<div class="disclaimer">Pour un parti représenté par plusieurs candidats, le score est la moyenne de leurs taux d’accord, chacun comptant autant. '+(session.mode==='all'?'Le parcours intégral contient un nombre inégal de mesures selon les programmes. ':'Les programmes retenus disposent d’un nombre presque égal de cartes ; une nouvelle partie peut en comparer d’autres. ')+'Sur peu de cartes, un seul avis peut bouleverser le classement.</div><h2 class="result-section-title">Détail par candidat</h2><p class="section-help">Ouvrez un parti pour voir les candidats et leurs scores. Une seule candidature est actuellement relevée pour chaque parti nommé dans ce corpus.</p>'+candidateCards+'<div class="detailhead"><h2>Vos réponses, mesure par mesure</h2><select class="filter" id="filter" aria-label="Filtrer les réponses"><option value="all">Toutes les sources</option>'+keys.sort((a,b)=>(person(a)?.name||'').localeCompare(person(b)?.name||'')).map(k=>'<option value="'+E(k)+'">'+E(person(k)?.name||k)+'</option>').join('')+'</select></div><div id="details"></div><div class="endactions"><button class="primary" id="again">Nouveau parcours</button><button class="secondary" id="browse">Explorer le corpus</button></div></div>';
 function draw(k='all'){const a=seen.filter(m=>k==='all'||m.candidateId===k);document.querySelector('#details').innerHTML=a.slice(0,(page+1)*30).map(m=>'<article class="detail"><div class="stance">'+({yes:'Pour',no:'Contre',skip:'Passée'}[m.vote])+'</div><div><p>'+E(m.cardTitle||m.title)+'</p><small>'+E(m.candidate)+' · '+E(m.party)+' · '+E(m.theme)+' · '+link(m)+'</small>'+(m.cardTitle&&m.cardTitle!==m.title?'<details><summary>Libellé d’origine</summary><p>'+E(m.title)+'</p></details>':'')+(m.detail?'<details><summary>Contexte du relevé</summary><p>'+E(m.detail)+'</p></details>':'')+'</div></article>').join('')+(a.length>(page+1)*30?'<button class="secondary load" id="more">Afficher 30 réponses de plus</button>':'');document.querySelector('#more')?.addEventListener('click',()=>{page++;draw(k)})}
 draw();document.querySelector('#filter').onchange=e=>{page=0;draw(e.target.value)};document.querySelector('#again').onclick=home;document.querySelector('#browse').onclick=()=>{page=0;location.hash='corpus'};
}
function catalog(){
 app.innerHTML='<div class="catalog-page"><div class="eyebrow">Inventaire et sources · '+E(corpus.generated)+'</div><h1>Le corpus, ligne par ligne.</h1><p class="lead">'+current.length.toLocaleString('fr-FR')+' propositions actuelles ; '+(corpus.items.length-current.length).toLocaleString('fr-FR')+' anciennes, séparées ; '+corpus.candidates.length+' candidatures recensées. Recherchez et ouvrez le document d’origine.</p><div class="catalog-controls"><label>Période<select id="period"><option value="2027">Publications 2027</option><option value="old">Archives 2022 / 2024</option><option value="all">Toutes les périodes</option></select></label><label>Candidature<select id="who"><option value="all">Toutes</option>'+corpus.candidates.slice().sort((a,b)=>a.name.localeCompare(b.name)).map(c=>'<option value="'+E(c.id)+'">'+E(c.name)+'</option>').join('')+'</select></label><label>Recherche<input id="query" type="search" placeholder="Mesure, thème, candidat…"></label></div><div class="countline" id="count"></div><div id="list"></div><div class="inventory"><h2>Candidatures suivies</h2><p>« Aucune ligne » signifie qu’aucune proposition n’a été relevée par ces trois inventaires. Cela ne prouve pas l’absence de position.</p><div class="inventory-grid">'+corpus.candidates.slice().sort((a,b)=>a.name.localeCompare(b.name)).map(c=>'<div><strong>'+E(c.name)+'</strong><small>'+E(c.party)+' · '+c.currentCount+' actuelles · '+c.archiveCount+' anciennes</small>'+(c.program?'<a href="'+E(c.program)+'" target="_blank" rel="noopener">Document indiqué</a>':'')+'</div>').join('')+'</div></div><div class="disclaimer">Relevés : <a href="'+E(corpus.credits[0].url)+'" target="_blank">Ratio 2027</a> et <a href="'+E(corpus.credits[1].url)+'" target="_blank">Swipe Your President</a> et <a href="'+E(corpus.credits[2].url)+'" target="_blank">PresiTracker2027</a>, Licence Ouverte 2.0. Leurs découpages peuvent différer du nombre de mesures annoncé par les partis. Les formulations courtes peuvent omettre des conditions : consultez le passage original.</div><button class="secondary" id="backHome">Retour à l’accueil</button></div>';
 const period=document.querySelector('#period'),who=document.querySelector('#who'),query=document.querySelector('#query');
 function draw(){const p=period.value,k=who.value,q=query.value.trim().toLocaleLowerCase('fr');const a=corpus.items.filter(m=>(p==='all'||(p==='old'?m.period!=='2027':m.period==='2027'))&&(k==='all'||m.candidateId===k)&&(!q||(m.title+' '+m.detail+' '+m.theme+' '+m.candidate).toLocaleLowerCase('fr').includes(q)));document.querySelector('#count').textContent=a.length.toLocaleString('fr-FR')+' lignes trouvées · par lots de 30';document.querySelector('#list').innerHTML=a.slice(0,(page+1)*30).map(m=>'<article class="catalog-item"><div class="tag">'+E(m.theme)+' · '+E(m.period)+'</div><h3>'+E(m.title)+'</h3><p>'+E(m.candidate)+' · '+E(m.party)+'</p><div class="source-row">'+link(m)+' <span>Relevé : '+E(m.dataset)+(m.reference?' · '+E(m.reference):'')+'</span></div>'+(m.detail?'<details><summary>Contexte du relevé</summary><p>'+E(m.detail)+'</p></details>':'')+'</article>').join('')+(a.length>(page+1)*30?'<button class="secondary load" id="more">Afficher 30 lignes de plus</button>':'');document.querySelector('#more')?.addEventListener('click',()=>{page++;draw()})}
 [period,who,query].forEach(el=>el.addEventListener(el===query?'input':'change',()=>{page=0;draw()}));draw();document.querySelector('#backHome').onclick=()=>{location.hash='';render()};
}
function render(){if(location.hash==='#corpus')catalog();else if(!session)landing();else if(session.answers.length<session.ids.length)game();else results()}
document.querySelector('#homeLink').onclick=e=>{e.preventDefault();if(session&&session.answers.length<session.ids.length&&!confirm('Effacer le parcours en cours ?'))return;home()};
document.addEventListener('keydown',e=>{if(!session||location.hash==='#corpus'||session.answers.length>=session.ids.length||['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName))return;if(e.key==='ArrowLeft')animateVote('no');if(e.key==='ArrowRight')animateVote('yes');if(e.key==='ArrowDown')animateVote('skip')});
window.addEventListener('hashchange',()=>{page=0;render()});
app.innerHTML='<div class="loading">Chargement des mesures sourcées…</div>';
fetch('corpus.json').then(r=>{if(!r.ok)throw Error('Corpus indisponible');return r.json()}).then(d=>{corpus=d;current=d.items.filter(m=>m.period==='2027');const seen=new Set();playable=current.filter(m=>{if(m.cardReview==='ambiguous')return false;const key=m.candidateId+'|'+m.title.toLocaleLowerCase('fr').replace(/[^\p{L}\p{N}]+/gu,'');if(seen.has(key))return false;seen.add(key);return true});index=new Map(d.items.map(m=>[m.id,m]));try{const s=JSON.parse(localStorage.getItem(KEY));if(s?.ids?.length&&Array.isArray(s.answers)&&s.ids.every(id=>index.has(id)))session=s}catch{}render()}).catch(e=>{app.innerHTML='<p class="empty">Le corpus n’a pas pu être chargé. Rechargez la page.</p>';console.error(e)});
