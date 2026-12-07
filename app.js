'use strict';
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
let graph,items,args,data,sb,off,cur,switches,selected,touched,baseExplanation,afterGraph,phase='after',graphShown=false,attach;
const idName=id=>id.split('#').pop();
const marks={accepted:'■',rejected:'×',undecided:'◧',unsupported:'□'};
const details={'no-argument':'no argument for it','all-defeated':'every argument defeated'};
function statusNode(id,tag='span'){const n=el(tag);n.dataset.status=id;return n;}
function button(id,...parts){const b=el('button');b.append(...parts);b.onclick=()=>select(id);return b;}
const clip=(t,n=60)=>t.length>n?t.slice(0,n-1)+'…':t;
// Evidence kinds are SKOS concept names (RandomisedTrial); the page shows them in plain words.
const kindName=k=>k.replace(/([a-z])([A-Z])/g,'$1 $2').toLowerCase();
const repo=()=>$('repo-link').getAttribute('href');
function repoLink(path,text){const a=el('a',text||path);a.href=`${repo()}/blob/main/${path}`;return a;}
function anchor(hash,text){const a=el('a',text);a.href=hash;return a;}
function switchLabel(kind,id){if(kind==='conflicts'){const c=conflicts.get(id);return `${c.role}: ${c.title}`;}return `source passage: ${clip(items.get(id).text,70)}`;}
// A small [on]/[off] control. `target` is the label that gets struck through while the item is off.
function sw(kind,id,target){const b=el('button','','sw');b.type='button';b.setAttribute('role','switch');b.setAttribute('aria-label',switchLabel(kind,id));b.onclick=()=>{const set=off[kind];set.has(id)?set.delete(id):set.add(id);touched=true;refresh();};switches.push({btn:b,kind,id,target});return b;}
let conflicts=new Map();
function referenceSummary(label){const s=el('summary');const match=label.match(/^(\[\d+\]) (.*)$/);if(match){s.append(el('span',match[1],'reference-number'),document.createTextNode(' '+match[2]));}else{s.textContent=label;}return s;}
// One quoted passage: the quote, its locator and evidence kind, and its switch when the sandbox can turn it off.
function passageParts(p,withSwitch){const meta=el('p',undefined,'passage-meta');meta.append(p.locator||'');if(p.evidence_kind)meta.append(' · ',el('span',kindName(p.evidence_kind),'tag'));const out=[el('blockquote',p.quote),meta];
 if(withSwitch&&sb.premises.includes(p.id)){const row=el('p',undefined,'sandbox-row'),name=el('span','This passage','sw-name');row.append(name,' ',sw('premises',p.id,name));out.push(row);}return out;}
function sourceNote(p,label){const d=el('details',undefined,'source-note');d.append(referenceSummary(label),...passageParts(p,false));const a=el('a',p.source_title||p.title);a.href=p.url;d.append(a);return d;}
function select(id){const p=items.get(id);if(!p)return;selected=id;const d=$('detail');d.replaceChildren(el('h3',`${idName(id)}. ${p.text}`));if(p.status){const line=statusNode(id,'p');d.append(line);paintStatus(line);}if(p.rationale)d.append(el('p',p.rationale));if(p.quote)d.append(sourceNote(p,'Exact source passage'));const incoming=graph.attacks.filter(a=>args.get(a.target).conclusion===id||args.get(a.on).inference===id);incoming.forEach(a=>d.append(el('p',`${a.kind}: ${items.get(args.get(a.attacker).conclusion).text} ${a.critical_question}`)));d.focus({preventScroll:true});}
// Prose below is built from data.json only: every count, status and objection title comes from the graph.
const WORDS=['zero','one','two','three','four','five','six','seven','eight','nine','ten'];
const num=n=>WORDS[n]||String(n);
const quoted=t=>`“${t.replace(/\.$/,'')}”`;
const joinList=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a[a.length-1];
const cap=t=>t.charAt(0).toUpperCase()+t.slice(1);
const plural=(n,one,many)=>n===1?one:many;
const stepName=s=>s.main?'the main claim':`step ${s.order}`;
const ruleText=r=>r.text.replace(/^[\w-]+: /,'').replace(/\.$/,'');
function mark(s){return `${marks[s]||'□'} ${s}`;}

// Where each objection and reply sits: an objection on a line of support (the inference concluding a key
// step, or anything that line rests on), a reply on the objection whose argument it attacks.
function attachments(g){const keys=new Set(g.steps.map(s=>s.id)),concluding=new Map();
 g.inferences.forEach(r=>concluding.set(r.conclusion,[...(concluding.get(r.conclusion)||[]),r]));
 function closure(start,stop){const seen=new Set(),todo=[start];while(todo.length){const x=todo.pop();if(seen.has(x))continue;seen.add(x);
  if(stop.has(x)&&x!==start)continue;const r=g.inferences.find(i=>i.id===x);if(r)r.premises.forEach(q=>todo.push(q));
  else(concluding.get(x)||[]).forEach(i=>todo.push(i.id));}return seen;}
 const lines=g.inferences.filter(r=>keys.has(r.conclusion)),reach=new Map(lines.map(r=>[r.id,closure(r.id,keys)]));
 const live=g.conflicts.filter(c=>c.switchable),onLine=new Map(),onObjection=new Map(),onStep=new Map();
 live.filter(c=>c.role==='objection').forEach(c=>{if(keys.has(c.target)){onStep.set(c.target,[...(onStep.get(c.target)||[]),c]);return;}
  const line=lines.find(r=>reach.get(r.id).has(c.target));if(line)onLine.set(line.id,[...(onLine.get(line.id)||[]),c]);});
 const objections=live.filter(c=>c.role==='objection');
 live.filter(c=>c.role==='reply').forEach(c=>{const o=objections.find(x=>closure(x.attacker,keys).has(c.target));if(o)onObjection.set(o.id,[...(onObjection.get(o.id)||[]),c]);});
 const restsOn=r=>g.steps.find(s=>!s.main&&s.id!==r.conclusion&&reach.get(r.id).has(s.id));
 return {lines,onLine,onObjection,onStep,restsOn};}
// A line of support named by what it rests on: a key step, or the update source that added it.
function lineName(g,r){const step=attach.restsOn(r);if(step)return `the line through ${stepName(step)}`;
 const src=g.update&&g.update.sources.find(s=>s.added.inferences.includes(r.id)),others=g.steps.filter(s=>!s.main);
 const skips=others.length?`, which bypasses ${others.length===1?'step 1':`steps ${joinList(others.map(s=>String(s.order)))}`},`:'';
 if(src){const org=(src.creator.match(/\(([^)]+)\)$/)||[])[1]||src.creator;return `the ${org} line${skips}`;}
 return `a direct line${skips}`;}
const blockers=(g,id)=>(attach.onLine.get(id)||[]).filter(c=>!c.answered&&statusOf(g,c.attacker)==='accepted');
const statusOf=(g,id)=>(g.propositions.find(p=>p.id===id)||{}).status;
// Objections whose removal alone moves the main claim, from the computed interventions.
function holders(g,role){return g.cruxes.interventions.filter(x=>x.operation==='remove'&&x.effects.some(e=>e.proposition===g.main)&&conflicts.has(x.id)&&conflicts.get(x.id).role===role).map(x=>conflicts.get(x.id));}

function openingText(g){const main=items.get(g.main),pra=g.steps.length<2,pl=data.pipeline;
 const all=[...g.propositions.filter(p=>p.review_status!=='generated'),...g.inferences],approved=all.filter(p=>p.review_status==='approved').length,signedN=(g.curation||[]).filter(c=>c.signed_on).length;
 const what=pra?'This tab reconstructs one inference from Wisakanto et al. (2025), “Adapting Probabilistic Risk Assessment for AI”, as an argument map; it is my reading, not the authors’ formalisation.'
  :'This is an argument map of one contested claim about AI progress, which I built to show how I would do argumentation-platform work.';
 const who=`Models drafted the ${pl&&!pra?'extraction and the ':''}graph text; I designed the schema and the semantics, and my review of each item is still pending (${approved} of ${all.length} graph items approved).${signedN?` I have signed off the ${num(signedN)} ${plural(signedN,'decision','decisions')} in section 3 that narrow or withdraw a claim.`:''}${pl&&!pra?(pl.second?` Three models from other families labelled ${pl.second.retest?`two samples of ${pl.second.sample} extractions`:`a sample of ${pl.second.sample} extractions`} blind; section 6 gives what they found, including what my checker missed${pl.second.retest?' and a rewrite of it that I did not keep':''}.`:` ${pl.review.labelled} of ${pl.review.sample} sampled extractions are labelled.`):''}`;
 return [what,who,verdictSentence(g,main)];}
function verdictSentence(g,main){const name=g.steps.length<2?'The conclusion':'The main claim';
 if(main.status==='accepted'){const r=holders(g,'reply');return r.length?`${name} comes out accepted, and it holds only while ${plural(r.length,'the reply','the replies')} ${joinList(r.map(c=>quoted(c.title)))} ${plural(r.length,'stands','stand')}.`:`${name} comes out accepted.`;}
 const h=holders(g,'objection');if(!h.length)return `${name} comes out ${main.status}.`;
 const tail=h.every(c=>!c.answered)?' that no source answers':h.every(c=>c.answered)?', each contested by a reply':'';
 return `${name} comes out ${main.status}, held there by ${num(h.length)} ${plural(h.length,'objection','objections')}${tail}: ${joinList(h.map(c=>quoted(c.title)))}.`;}
// Section 1: one reason per key step, naming only the objections that decide it.
function stepWhy(g,s){const lines=attach.lines.filter(r=>r.conclusion===s.id),all=lines.flatMap(r=>attach.onLine.get(r.id)||[]),answered=all.filter(c=>c.answered),block=lines.flatMap(r=>blockers(g,r.id));
 if(s.main&&lines.length>1&&lines.every(r=>blockers(g,r.id).length))return `It has ${num(lines.length)} lines of support, and an objection with no reply defeats each one: ${lines.map(r=>`${lineName(g,r)} falls to ${joinList(blockers(g,r.id).map(c=>quoted(c.title)))}`).join('; ')}.`;
 const out=[];
 if(s.status==='undecided'&&answered.length)out.push(s.order%2?`${cap(plural(answered.length,'its objection','its objections'))} ${joinList(answered.map(c=>quoted(c.title)))} ${plural(answered.length,'meets a reply','meet replies')}, and nothing in the graph ranks one side above the other.`:`No preference decides between ${joinList(answered.map(c=>quoted(c.title)))} and ${plural(answered.length,'its reply','the replies')}.`);
 if(s.status==='accepted')out.push(answered.length?`${cap(plural(answered.length,'its objection','its objections'))} ${joinList(answered.map(c=>quoted(c.title)))} ${plural(answered.length,'meets a reply that stands','meet replies that stand')}.`:all.length?'':'No objection reaches it.');
 if(s.status==='rejected')out.push('An argument against it survives.');
 if(block.length)out.push(`${joinList(block.map(c=>quoted(c.title)))} ${plural(block.length,'has no reply and removes','have no reply and remove')} only the line ${plural(block.length,'it targets','they target')}.`);
 if(!out.length&&s.status==='unsupported')out.push('No argument for it survives.');
 return out.join(' ');}
function preferredText(g,id){const c=(g.preferred&&g.preferred.claims||[]).find(x=>x.id===id);return c?`accepted in ${c.accepted_in} of ${c.of} preferred extensions`:'';}
function renderSteps(g){const box=$('steps');box.replaceChildren();const before=g.steps.filter(s=>!s.main);$('steps-intro').hidden=!before.length;
 before.forEach(s=>{const li=el('li');li.append(el('p',`Step ${s.order}. ${s.text}`,'step-text'));const line=el('p',undefined,'status-line');line.append(statusNode(s.id));const pt=preferredText(g,s.id);if(pt)line.append(` · ${pt}`);li.append(line,el('p',stepWhy(g,s),'step-why'));box.append(li);});}
function renderCuration(g){const box=$('curation'),wrap=$('curation-wrap');box.replaceChildren();wrap.hidden=!g.curation.length;
 const signed=g.curation.filter(c=>c.signed_on),allSigned=signed.length===g.curation.length,sameDay=new Set(signed.map(c=>c.signed_on)).size===1;
 $('curation-title').textContent='Withdrawn or narrowed'+(!signed.length?', waiting for my sign-off':allSigned&&sameDay?`, signed off on ${signed[0].signed_on}`:'');
 g.curation.forEach(c=>{const d=el('div',undefined,'curation-item');const label=c.decision==='hedged'?'Narrowed':'Withdrawn';
  d.append(el('p',`${label}: ${quoted(c.text)}`));d.append(el('p',`Why: ${c.rationale}`));
  if(c.replacement){const r=items.get(c.replacement);if(r)d.append(el('p',`Asserted instead: ${quoted(r.text)} (${r.status})`));}
  if(signed.length&&!(allSigned&&sameDay))d.append(el('p',c.signed_on?`Signed off by ${c.signed_by} on ${c.signed_on}.`:'Waiting for my sign-off.'));
  box.append(d);});}
// Section 3: critical questions no recorded objection raises, on the lines of support of the key steps.
function renderGaps(g){const box=$('gaps-list');box.replaceChildren();const lineIds=new Set(attach.lines.map(r=>r.id)),shown=g.cq_gaps.filter(x=>lineIds.has(x.inference));
 const infs=new Set(g.cq_gaps.map(x=>x.inference)).size;
 $('gaps-intro').textContent=`${g.cq_gaps.length} critical questions of the schemes in use have no recorded objection, across ${infs} ${plural(infs,'inference','inferences')}. Each one is an objection nobody has written yet. ${shown.length?`On the lines of support for the key steps, ${num(shown.length)} ${plural(shown.length,'is','are')} open:`:'None is open on the lines of support for the key steps.'}`;
 attach.lines.forEach(r=>{const qs=shown.filter(x=>x.inference===r.id);if(!qs.length)return;const li=el('li');li.append(el('p',`${cap(ruleText(r))}:`,'gap-line'));const ul=el('ul');qs.forEach(q=>{const x=el('li',q.text);x.append(' ',el('span',q.scheme,'tag'));ul.append(x);});li.append(ul);box.append(li);});}
function renderSources(g){const box=$('sources');box.replaceChildren();const docs=new Map();
 g.propositions.filter(p=>p.quote).forEach(p=>{const k=p.url||p.source_title;if(!docs.has(k))docs.set(k,{title:p.source_title,url:p.url,passages:[]});docs.get(k).passages.push(p);});
 [...docs.values()].forEach((d,i)=>{const n=el('details',undefined,'source-note');n.append(referenceSummary(`[${i+1}] ${d.title}${d.passages.length>1?` (${d.passages.length} passages)`:''}`));d.passages.forEach(p=>n.append(...passageParts(p,true)));const a=el('a','Open the source');a.href=d.url;n.append(a);box.append(n);});}
function renderNotes(g){const obs=g.notes.filter(n=>n.kind==='observation-for-authors');$('authors').hidden=!obs.length;const box=$('authors-notes');box.replaceChildren();
 obs.forEach(n=>{box.append(el('h3',n.title),el('p',n.body));n.citations.forEach((c,i)=>box.append(sourceNote({quote:c.quote,locator:c.locator,url:c.url,source_title:c.citation},`[${i+1}] ${c.citation}`)));});}
function renderMethod(g){const box=$('method');box.replaceChildren();const count=g.propositions.filter(p=>p.extraction_check==='verified').length,prefs=g.preferences.length;
 const all=[...g.propositions.filter(p=>p.review_status!=='generated'),...g.inferences];
 [`Statuses come from grounded semantics with weakest-link ordering. Section 1 adds preferred semantics, counted over the extensions.`,
  `I checked ${count} passages word for word against saved copies of their sources. A matching quote shows the source says it, not that it is true.`,
  `Section 2 takes objections and replies out of the graph, alone and in combinations of up to three, and solves again; premises and inferences stay. Taking an objection out supplies no evidence. It shows what the verdict depends on.`,
  `“Unsupported” has two cases, no argument at all or every argument defeated, and the status line says which. “Rejected” means an argument against the claim survives.`,
  `The switches recompute statuses in your browser with the same rules as the Python solver; the test suite compares the two case by case.`,
  `${all.filter(p=>p.review_status==='approved').length} of ${all.length} items are approved. The rest stay marked proposed until I sign them.`,
  ...(g.steps.length<2?['The PRA tab is my reconstruction of one inference from Wisakanto et al. (2025), not the authors’ formalisation.']:[])].forEach(t=>box.append(el('p',t)));
 const wrap=$('preference-case');wrap.hidden=!prefs;const pc=$('preference-text');pc.replaceChildren();if(!prefs)return;
 const rule=g.preferences.find(p=>g.inferences.some(r=>r.id===p.preferred))||g.preferences[0],prem=g.preferences.find(p=>p!==rule),loser=g.inferences.find(r=>r.id===rule.dispreferred);
 const strip=t=>t.replace(/^(Source-based reason|The same reason, stated on the premises)\. /,''),low=t=>t.charAt(0).toLowerCase()+t.slice(1);
 pc.append(el('p',`Most judgments of strength here are written as objections. One is a preference: ${low(rule.title.replace(/ \(.*\)$/,''))}. ${strip(rule.rationale)}`));
 if(prem)pc.append(el('p',`I state it twice, on the inferences and on the quoted premises: ${low(strip(prem.rationale))}`));
 if(loser&&items.get(loser.conclusion))pc.append(el('p',`With both in place, the claim ${quoted(items.get(loser.conclusion).text)} comes out ${statusOf(g,loser.conclusion)}. Writing the same judgment as an undercutter gives the same statuses (tests/test_preference_case.py).`));}
// The page shows the graph after its update files; the switch in the update section redraws the base graph.
function render(g){afterGraph=g;[...$('tabs').children].forEach((a,i)=>{if(data.graphs[i]===g)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
 renderUpdate(g);draw(g.update&&phase==='before'?g.update.before:g);}
function renderUpdate(g){const u=g.update;$('update').hidden=!u;if(!u)return;
 $('update-heading').textContent=u.heading;$('update-summary').textContent=u.summary.join(' ');
 $('update-steps').replaceChildren(...u.steps.map(s=>el('li',`${cap(stepName(s))}: ${mark(s.before)} → ${mark(s.after)}${s.before===s.after?' (unchanged)':' (moved)'}`)));
 $('update-sources').replaceChildren(...u.sources.map((s,i)=>{const p=el('p',undefined,'update-source'),a=el('a',`[${i+1}] ${s.citation}`,'small');a.href=s.url;p.append(a,el('br'),s.text);return p;}));
 const choices=$('update-choices');choices.replaceChildren();g.notes.filter(n=>n.kind==='modelling-choice').forEach(n=>{const d=el('details',undefined,'choice');const eff=n.alternative?(n.alternative.effects.length?`the alternative would change ${n.alternative.effects.length} key ${plural(n.alternative.effects.length,'status','statuses')}`:'the alternative changes no status'):'';
  d.append(el('summary',`A modelling choice: ${n.title}${eff?` (${eff})`:''}`),el('p',n.body));choices.append(d);});
 pressPhase();}
function pressPhase(){$('after-button').setAttribute('aria-pressed',String(phase==='after'));$('before-button').setAttribute('aria-pressed',String(phase==='before'));}
function showPhase(p){phase=p;pressPhase();if(afterGraph&&afterGraph.update)draw(p==='before'?afterGraph.update.before:afterGraph);}
$('after-button').onclick=()=>showPhase('after');$('before-button').onclick=()=>showPhase('before');
function renderFindings(g){const box=$('findings');box.replaceChildren();const seenWatch=new Set(),seenSource=new Set();
 g.cruxes.findings.forEach(f=>{const li=el('li');li.append(el('p',f.text));const row=el('p',undefined,'sandbox-row');
  f.items.filter(i=>conflicts.has(i)&&conflicts.get(i).switchable).forEach(i=>{const item=el('span',undefined,'sw-item'),name=el('span',`“${conflicts.get(i).title}”`,'sw-name');item.append(name,' ',sw('conflicts',i,name));row.append(item);});
  if(row.children.length){row.prepend(el('span','Switches: ','small'));li.append(row);}
  f.settled_by.forEach(t=>li.append(el('p',`What would settle it, as I read it: ${t}`,'settlement')));
  (f.watch||[]).forEach(w=>{const key=w.text?w.text+w.url:w.title;if(seenWatch.has(key))return;seenWatch.add(key);const p=el('p',undefined,'settlement');
   if(w.text){p.append(`What to watch: ${w.text} `);if(w.url){const a=el('a',w.url.replace(/^https?:\/\//,'').replace(/\/$/,''));a.href=w.url;p.append(a);}}else p.append(`What to watch: I found no public indicator for ${quoted(w.title)}.`);li.append(p);});
  const list=el('div',undefined,'finding-sources');f.sources.filter(q=>!seenSource.has(q.url)).forEach(q=>{seenSource.add(q.url);const d=el('details',undefined,'source-note');d.append(referenceSummary(`[${seenSource.size}] ${q.citation}`));q.passages.forEach(p=>{d.append(el('blockquote',p.quote),el('p',p.locator,'small'));});const a=el('a','Source');a.href=q.url;d.append(a);list.append(d);});
  if(list.children.length)li.append(list);box.append(li);});
 if(!g.cruxes.findings.length)box.append(el('li','No single conflict removal changes the main claim.'));}
function draw(g){graph=g;items=new Map([...g.propositions,...g.inferences].map(p=>[p.id,p]));args=new Map(g.arguments.map(a=>[a.id,a]));sb=g.sandbox;off={conflicts:new Set(),premises:new Set()};switches=[];touched=false;selected=null;conflicts=new Map(g.conflicts.map(c=>[c.id,c]));cur=Sandbox.evaluate(sb,off);attach=attachments(g);
 const attackerOf=new Map();g.conflicts.filter(c=>c.switchable).forEach(c=>attackerOf.set(c.attacker,[...(attackerOf.get(c.attacker)||[]),c.id]));
 $('opening').replaceChildren(...openingText(g).map(t=>el('p',t)));
 const main=g.steps.find(s=>s.main)||{id:g.main,order:1,main:true,status:items.get(g.main).status};
 $('claim-text').textContent=items.get(g.main).text;const v=$('verdict');v.replaceChildren(statusNode(g.main));const pt=preferredText(g,g.main);if(pt)v.append(el('span',` · ${pt}`,'preferred'));
 baseExplanation=stepWhy(g,main);$('verdict-explanation').textContent=baseExplanation;renderSteps(g);renderCuration(g);renderNotes(g);renderFindings(g);
 const all=$('sensitivity');all.replaceChildren(el('p',`${g.cruxes.interventions.length} single interventions; ${g.cruxes.minimum_sets.reduce((n,x)=>n+x.sets.length,0)} minimum sets found across ${g.cruxes.keys.length} tracked claims.`));g.cruxes.interventions.forEach(x=>all.append(el('p',`${x.operation} ${idName(x.id)}: ${x.effects.map(e=>`${idName(e.proposition)} ${e.before} → ${e.after}`).join('; ')||x.error||'no key status changes'}.`)));g.cruxes.minimum_sets.forEach(x=>all.append(el('p',`${idName(x.proposition)}, ${x.goal}: ${x.size===null?'no set found through size 3':x.sets.map(s=>`${s.items.map(idName).join(' + ')} → ${s.status}`).join('; ')}.`)));
 const outline=$('outline');outline.replaceChildren();const visited=new Set();function tree(id,path=new Set()){const li=el('li');const p=items.get(id);const head=button(id,`${idName(id)} · `);if(p.status){head.append(statusNode(id),' · ');}head.append(p.text);li.append(head);(attackerOf.get(id)||[]).forEach(c=>li.append(' ',sw('conflicts',c,head)));if(sb.premises.includes(id))li.append(' ',sw('premises',id,head));visited.add(id);if(path.has(id))return li;const next=new Set([...path,id]);const ul=el('ul');g.inferences.filter(r=>r.conclusion===id).forEach(r=>{const branch=el('li');branch.append(button(r.id,`${idName(r.id)} · ${r.text}`));const premises=el('ul');r.premises.forEach(q=>premises.append(tree(q,next)));branch.append(premises);ul.append(branch);});if(ul.children.length)li.append(ul);return li;}
 const treeRoot=el('ul');treeRoot.append(tree(g.main));outline.append(treeRoot);const rest=el('details');rest.append(el('summary','Objections, replies and remaining propositions'));const ul=el('ul');g.propositions.filter(p=>!visited.has(p.id)).forEach(p=>ul.append(tree(p.id)));rest.append(ul);outline.append(rest);
 renderGaps(g);renderSources(g);renderMethod(g);
 $('detail').replaceChildren();view(graphShown);refresh();
}
function caption(){const g=graph,before=phase==='before'&&afterGraph&&afterGraph.update&&g!==afterGraph?'Before the update. ':'';
 if(!graphShown)return `${before}Fig. 1. Argument graph for ${g.steps.length>1?'the main claim':'the PRA reconstruction'}, grounded semantics, weakest-link ordering. ${g.counts.propositions} propositions, ${g.counts.inferences} inferences.`;
 const shown=attach.lines.length+[...attach.onLine.values(),...attach.onObjection.values(),...attach.onStep.values()].reduce((n,x)=>n+x.length,0)+g.steps.length;
 return `${before}Fig. 1. The key steps, their lines of support, the objections to each line and the replies: ${shown} items. The outline lists all ${g.counts.propositions+g.counts.inferences}.`;}
function paintStatus(n){const id=n.dataset.status,s=cur.statuses[id],p=items.get(id);let t=`${marks[s]||'□'} ${s}`;if(s===p.status&&p.status_detail)t+=` (${details[p.status_detail]||p.status_detail})`;n.replaceChildren(t);if(s!==p.status)n.append(' ',el('span','changed','tag'));}
function note(){const n=$('sandbox-note');if(!touched){n.hidden=true;return;}n.hidden=false;n.replaceChildren();
 const names=[...[...off.conflicts].map(id=>`“${conflicts.get(id).title}”`),...[...off.premises].map(id=>`“${clip(items.get(id).text,50)}”`)];
 if(!names.length){n.append('Everything is on. ');}else{const now=cur.statuses[graph.main],was=items.get(graph.main).status;
  const others=graph.propositions.filter(p=>p.id!==graph.main&&cur.statuses[p.id]!==p.status).length;
  n.append(`Switched off: ${names.join(', ')}. The main claim is ${now===was?'still':'now'} ${mark(now)}${now===was?'':` (was ${mark(was)})`}. ${others?`${others} other ${others===1?'status differs':'statuses differ'} from the full graph. `:''}The findings below always describe the full graph. `);}
 const r=el('a','reset');r.href='#';r.onclick=e=>{e.preventDefault();off.conflicts.clear();off.premises.clear();refresh();n.focus();};if(names.length)n.append(r);}
function refresh(){cur=Sandbox.evaluate(sb,off);document.querySelectorAll('[data-status]').forEach(paintStatus);
 switches.forEach(w=>{const on=!off[w.kind].has(w.id);w.btn.textContent=on?'[on]':'[off]';w.btn.setAttribute('aria-checked',String(on));w.target.classList.toggle('is-off',!on);});
 note();$('verdict-explanation').textContent=off.conflicts.size+off.premises.size?'This is the result with the switches in section 2, not the full graph.':baseExplanation;
 if(graphShown)drawGraph();}
// The graph view: one block per key step, main claim first. Column 1 holds the step's lines of support,
// column 2 the objections to each line, column 3 the replies to each objection. Text wraps; nothing is cut.
function wrap(text,n){const out=[];let line='';text.split(/\s+/).forEach(w=>{while(w.length>n){if(line){out.push(line);line='';}out.push(w.slice(0,n));w=w.slice(n);}if(!line)line=w;else if((line+' '+w).length<=n)line+=' '+w;else{out.push(line);line=w;}});if(line)out.push(line);return out;}
function drawGraph(){const g=graph,host=$('graph'),ns='http://www.w3.org/2000/svg',W=624,G=14,C=(W-3*G)/3,X=[G,2*G+C,3*G+2*C],LH=15,CH=7.2;
 const svg=document.createElementNS(ns,'svg');const parts=[],edges=[];let y=4;
 const box=(x,yy,w,label,text,id,opts)=>{const lines=wrap(text,Math.floor((w-16)/CH)),h=26+lines.length*LH;parts.push({x,y:yy,w,h,label,lines,id,...opts});return h;};
 const status=id=>{const s=cur.statuses[id];return s?`${marks[s]} ${s}`:'';};
 // An attack arrow leaves the left edge of its box and enters the right edge of its target, inside the target's height.
 const attack=(fromX,fromY,toX,top,h,isOff)=>edges.push({d:`M${fromX},${fromY} H${fromX-G/2} V${Math.min(Math.max(fromY,top+12),top+h-12)} H${toX+2}`,cls:`edge rebut${isOff?' failed':''}`,arrow:true});
 [...g.steps].reverse().forEach(s=>{const sh=box(0,y,W,`${stepName(s)} · ${status(s.id)}`,s.text,s.id,{step:true}),stepBottom=y+sh;y=stepBottom+14;
  const slots=attach.lines.filter(r=>r.conclusion===s.id).map(r=>({r,objs:attach.onLine.get(r.id)||[]}));
  if((attach.onStep.get(s.id)||[]).length)slots.push({r:null,objs:attach.onStep.get(s.id)});
  let lastTick=null;
  slots.forEach(({r,objs})=>{const top=y,via=r&&attach.restsOn(r);
   const lh=box(X[0],top,C,r?`line · ${via?`via ${stepName(via)}`:'direct'}`:'on the step',r?ruleText(r):'Objections to the step itself',r?r.id:s.id,{});
   edges.push({d:`M${G/2},${top+12} H${X[0]}`,cls:'edge support-line'});lastTick=top+12;
   let oy=top;objs.forEach(c=>{const isOff=off.conflicts.has(c.id);const oh=box(X[1],oy,C,`objection · ${status(c.attacker)}`,c.title,c.attacker,{off:isOff});
    attack(X[1],oy+oh/2,X[0]+C,top,lh,isOff);let ry=oy;
    (attach.onObjection.get(c.id)||[]).forEach(d=>{const dOff=off.conflicts.has(d.id);const rh=box(X[2],ry,C,`reply · ${status(d.attacker)}`,d.title,d.attacker,{off:dOff});attack(X[2],ry+rh/2,X[1]+C,oy,oh,dOff);ry+=rh+8;});
    oy=Math.max(oy+oh+8,ry);});
   y=Math.max(top+lh+12,oy+4);});
  if(lastTick!==null)edges.push({d:`M${G/2},${stepBottom} V${lastTick}`,cls:'edge support-line'});
  y+=18;});
 const H=y;svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('width',W);svg.setAttribute('height',H);svg.setAttribute('class','layered');svg.setAttribute('aria-label','Key steps, lines of support, objections and replies. Each box is a keyboard accessible button.');
 const defs=document.createElementNS(ns,'defs');defs.innerHTML='<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke"/></marker>';svg.append(defs);
 edges.forEach(e=>{const p=document.createElementNS(ns,'path');p.setAttribute('d',e.d);p.setAttribute('class',e.cls);if(e.arrow)p.setAttribute('marker-end','url(#arrow)');svg.append(p);});
 parts.forEach(n=>{const grp=document.createElementNS(ns,'g');grp.setAttribute('tabindex','0');grp.setAttribute('role','button');grp.setAttribute('aria-label',`${n.label}: ${n.lines.join(' ')}`);grp.setAttribute('class',`${n.step?'step':''}${n.off?' off':''}`);grp.onclick=()=>select(n.id);grp.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select(n.id);}};
  const rect=document.createElementNS(ns,'rect');for(const [k,v] of Object.entries({x:n.x+.5,y:n.y+.5,width:n.w-1,height:n.h-1}))rect.setAttribute(k,v);grp.append(rect);
  const label=document.createElementNS(ns,'text');label.setAttribute('x',n.x+8);label.setAttribute('y',n.y+16);label.setAttribute('class','label');label.textContent=n.label;grp.append(label);
  n.lines.forEach((t,i)=>{const tx=document.createElementNS(ns,'text');tx.setAttribute('x',n.x+8);tx.setAttribute('y',n.y+34+i*LH);tx.textContent=t;grp.append(tx);});svg.append(grp);});
 const fig=el('div',undefined,'figure');fig.append(svg);host.replaceChildren(el('p','A rule on the left joins each line of support to the step above it. Arrows run from an objection to the line it attacks, and from a reply to the objection it answers. Faded boxes are switched off. Tap a box for its sources.','small'),fig);}
function view(show){graphShown=show;$('outline').hidden=show;$('graph').hidden=!show;$('outline-button').setAttribute('aria-pressed',String(!show));$('graph-button').setAttribute('aria-pressed',String(show));$('caption').textContent=caption();if(show)drawGraph();}
$('outline-button').onclick=()=>view(false);$('graph-button').onclick=()=>view(true);
// Sections 6 and 7 describe the whole prototype, not one tab.
function renderPipeline(){const pl=data.pipeline,box=$('errors-body');$('errors').hidden=!pl;if(!pl)return;box.replaceChildren();
 box.append(el('p',`One extraction run (${pl.run_ids.join(', ')}) read ${pl.sources} sources and proposed ${pl.claims} claims. ${pl.quotes_found===pl.claims?'Every quote was found word for word in its source':`${pl.quotes_found} of ${pl.claims} quotes were found word for word`}, so the errors sit between the quote and the claim. A second model with its own prompt flagged ${pl.flagged} of ${pl.claims}. Three of them:`));
 const ol=el('ol',undefined,'caught');pl.caught.forEach(c=>{const li=el('li');li.append(el('p',`${c.errors.map(e=>e.replace(/_/g,' ')).join(', ')} · ${c.source_id}, ${c.locator}`,'passage-meta'));
  li.append(el('p',`Claim as extracted: ${c.claim}`),el('p','Source passage:','small'),el('blockquote',c.passage),el('p',`The checker: ${c.explanation}`,'checker'));ol.append(li);});box.append(ol);
 box.append(el('p',`Codes on the ${pl.flagged} flagged claims (one claim can carry several):`));const codes=el('ul',undefined,'codes');pl.codes.forEach(x=>codes.append(el('li',`${x.code.replace(/_/g,' ')} ${x.count} of ${pl.flagged}`)));box.append(codes);
 const r=pl.review,s=pl.second;
 if(!s){box.append(el('p',r.labelled?`I have labelled ${r.labelled} of the ${r.sample} sampled items (data/extraction/REVIEW.md).`:`My labels on a sample of ${r.sample} items are pending (${r.labelled} of ${r.sample} done). Until they are in, nobody knows how often the checker is right, and “flagged” does not mean wrong.`));return;}
 const k=x=>Number(x).toFixed(2).replace('-','−'),W=['Zero','One','Two','Three','Four','Five','Six','Seven','Eight','Nine','Ten'],cap=n=>W[n]||String(n);
 box.append(el('h3','What the checker missed'));
 box.append(el('p',`I have not hand-labelled the sample of ${s.sample}. Three models from other families than the extractor and the checker (${s.annotators.join(', ')}) labelled it blind, twice: against the passage read in context, and against the quoted span alone, which is the checker’s rule.`));
 box.append(el('p',`Read in context, a majority of the three found an error in ${s.errors} of ${s.sample} claims. The checker had flagged ${s.errors_caught} of those ${s.errors} and passed ${s.errors_missed}. ${cap(s.errors_filing)} of the ${s.errors} are claims filed under the wrong step; the others change what the source says. Of the checker’s ${s.flags} flags in the sample, ${s.flags_accepted} are claims the three accept in context: the claim holds, and the quoted span is too short to carry it alone.`));
 box.append(el('p',`The three agree with each other only moderately (Fleiss’ kappa ${k(s.fleiss_passage)} in context, ${k(s.fleiss_quote)} on the quote alone; unanimous on ${s.unanimous} of ${s.sample} in context). On this sample the checker’s agreement with their majority is weak (Cohen’s kappa ${k(s.kappa_checker_passage)} in context, ${k(s.kappa_checker_quote)} on the quote alone).${s.missed.length?' Claims the checker passed and every annotator rejected:':''}`));
 if(s.missed.length){const ol=el('ol',undefined,'caught');s.missed.forEach(c=>{const li=el('li'),n=c.notes[c.notes.length-1];li.append(el('p',`${[...new Set(c.notes.map(x=>x.verdict.replace(/_/g,' ')))].join(', ')} · ${c.source_id}, ${c.locator}`,'passage-meta'));
  li.append(el('p',`Claim as extracted: ${c.claim}`),el('p','Source passage:','small'),el('blockquote',c.passage),el('p',`${n.annotator}: ${n.note}`,'checker'));ol.append(li);});box.append(ol);}
 const t=s.retest;
 if(!t){box.append(el('p','What I take from it: the checker needs two questions, asked apart. Does the source support the claim in context, and does the quoted span carry it. Filing under a step should be scored on its own. Labels, prompts and the agreement script are in data/extraction/annotators/ and scripts/.'));return;}
 box.append(el('h3','A second sample, and a rewrite I did not keep'));
 box.append(el('p',`I rewrote the check as three questions asked apart: does the passage support the claim, does the quoted span carry it alone, and is the claim filed under the right step. I wrote it with the first sample’s labels in front of me, froze it, and drew a second sample of ${t.sample} from the rest of the queue. The same annotators labelled it blind.`));
 box.append(el('p',`On the second sample a majority found an error in ${t.errors} of ${t.sample} claims (Fleiss’ kappa ${k(t.fleiss_passage)}, unanimous on ${t.unanimous}). The checker as it ran in the pipeline had flagged ${t.stored.caught} of those ${t.errors}, so its result on the first sample did not repeat. Over both samples it flagged ${t.both.caught} of ${t.both.errors} errors, and ${t.both.false_flags} of its ${t.both.flags} flags are claims the annotators accept in context. So “flagged” mostly means a short quote, and “verified” means that one model raised no objection.`));
 box.append(el('p',`Then both prompts on the second sample, on the checker’s model and on one more, in the same small batches (errors flagged, flags raised, Cohen’s kappa with the majority):`));
 const ul=el('ul',undefined,'codes');t.runs.forEach(r=>{ul.append(el('li',`${r.model}, original check: ${r.original.caught} of ${r.original.errors}, ${r.original.flags} flags, ${k(r.original.kappa)}`),el('li',`${r.model}, rewritten check: ${r.rewrite.caught} of ${r.rewrite.errors}, ${r.rewrite.flags} flags, ${k(r.rewrite.kappa)}`));});box.append(ul);
 const up=t.runs.filter(r=>r.rewrite.kappa>r.original.kappa).map(r=>r.model),down=t.runs.filter(r=>r.rewrite.kappa<=r.original.kappa).map(r=>r.model);
 const verdict=up.length&&down.length?`The rewrite did better than the original on ${up.join(' and ')} and worse on ${down.join(' and ')}, so I have not adopted it, and the pipeline still runs the original check.`:up.length?`The rewrite did better than the original on every model I tried, on one sample and one run each.`:`The rewrite did no better than the original, so I have not adopted it, and the pipeline still runs the original check.`;
 const first=t.runs.every(r=>r.rewrite_first_sample.caught===r.rewrite_first_sample.errors)?` On the first sample, the one I used to write it, it had flagged ${t.runs[0].rewrite_first_sample.caught} of ${t.runs[0].rewrite_first_sample.errors} on ${t.runs.length===2?'both models':'every model'}.`:'';
 box.append(el('p',verdict+first));
 box.append(el('p',`What I take from it: ${t.sample} items are too few to rate a checker, and the annotators are a soft reference, since they often disagree with each other. Each run happened once, so I cannot size the noise. Before changing the checker I would want a larger sample with human labels and repeated runs. Labels, prompts, answers and scripts are in data/extraction/annotators/, data/extraction/check-v2/ and scripts/.`));}
function renderShows(){const g=data.graphs[0],pl=data.pipeline,box=$('shows-list');box.replaceChildren();const hedged=g.curation.filter(c=>c.decision==='hedged').length,withdrawn=g.curation.filter(c=>c.decision==='withdrawn').length;const signedAll=g.curation.length>0&&g.curation.every(c=>c.signed_on&&c.signed_on===g.curation[0].signed_on);
 const rows=[
  ['Extend ontologies and knowledge-graph schemas for claims, evidence, argument structures, defeaters and confidence.','An RDF vocabulary aligned with AIF, SHACL rules, and PROV-O provenance down to the quoted passage. Each passage carries an evidence kind, shown in section 4, and it stays out of the acceptability computation.',[repoLink('src/argraph/ontology/argraph.ttl','vocabulary'),repoLink('src/argraph/ontology/shapes.ttl','SHACL shapes'),repoLink('docs/DESIGN.md')]],
  ['Implement defeasible argumentation: ASPIC+, Dung frameworks, argument schemes.','A restricted ASPIC+ fragment compiled to a Dung framework and labelled under grounded semantics, with preferred extensions counted in section 1. Each scheme carries its critical questions as nodes.',[anchor('#claim','section 1'),repoLink('src/argraph/aspic.py'),repoLink('src/argraph/dung.py')]],
  ['Run and quality-check the LLM pipelines that populate the graph: cross-checks, provenance, a human in the loop.',pl?`${pl.claims} extracted claims, each quote checked word for word and each claim read by a second model. Section 6 shows what it caught. My labels on the review sample are ${pl.review.labelled?'in progress':'still pending'}.`:'Not part of this build.',[anchor('#errors','section 6'),repoLink('docs/pipeline.md')]],
  ['Design how agents coordinate.','Extractor, checker and curator are separate roles that pass typed records. Nothing they write counts before a review status says so, and nothing is dropped: an item that fails a check stays in the queue with its failure.',[repoLink('src/argraph/pipeline/')]],
  ['Pre-harden arguments by mapping counterarguments and known defeaters.','The gap map in section 3 lists the critical questions no objection raises yet. Section 2 shows which objections move the verdict, each with a switch.',[anchor('#gaps','section 3'),anchor('#moves','section 2')]],
  ['Export to formats for other audiences.','The page prose is written from data.json, so it changes when a status changes. A separate brief for policy readers or journalists is not built yet.',[repoLink('src/argraph/static/app.js')]],
  ['Keep current on AI safety, capabilities and governance.',g.update?`${cap(num(g.update.sources.length))} sources from late 2026 entered as update files over an untouched base. Each crux in section 2 names a public indicator to watch.`:'',[anchor('#update','the update'),repoLink('docs/live-update.md')]],
  ['Judge when a claim needs hedging or withdrawal.',`${cap(num(hedged))} ${plural(hedged,'step','steps')} narrowed and ${num(withdrawn)} ${plural(withdrawn,'line','lines')} of support withdrawn, each with its reason. ${signedAll?`I signed ${g.curation.length===2?'both':'them'} on ${g.curation[0].signed_on}.`:`${g.curation.length===2?'Both wait':'They wait'} for my sign-off.`}`,[anchor('#curation-wrap','section 3')]],
  ['Philosophy of science: defeaters, burden of proof, inference to the best explanation, underdetermination.','Undercutters and rebuttals are separate attack types. The schemes include inference to the best explanation and argument from lack of evidence, each with its critical questions. On the PRA tab, who must show that a search was thorough is listed as an open question.',[anchor('#pra','PRA tab'),repoLink('docs/modelling-notes.md')]],
  ['Fluent vibecoding, good code, graph query languages.','Python with a test suite, a command-line tool, and named SPARQL queries for the competency questions. Much of the code was written with models; the tests are how I check it.',[repoLink('src/argraph/queries.py'),repoLink('tests/')]]];
 rows.forEach(([duty,text,links])=>{const dt=el('dt',duty),dd=el('dd');dd.append(el('p',text));if(links.length){const p=el('p',undefined,'see');p.append('See ');links.forEach((a,i)=>{if(i)p.append(i===links.length-1?' and ':', ');p.append(a);});dd.append(p);}box.append(dt,dd);});}
data=JSON.parse($('site-data').textContent);data.graphs.forEach(g=>{const a=el('a',g.steps.length>1?'Main claim':'PRA reconstruction');a.href='#'+g.id;a.onclick=e=>{e.preventDefault();history.replaceState(null,'','#'+g.id);render(g);};$('tabs').append(a);});
renderPipeline();renderShows();
render(data.graphs.find(g=>'#'+g.id===location.hash)||data.graphs[0]);
if(typeof window!=='undefined')window.addEventListener('hashchange',()=>{const g=data.graphs.find(x=>'#'+x.id===location.hash);if(g&&g!==afterGraph){render(g);window.scrollTo(0,0);}});
