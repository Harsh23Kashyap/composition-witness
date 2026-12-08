'use strict';
const PAYLOAD_SHA='dae847d4c26885bba1924714c72a2351b4de0adcae0858c5119f4f02c00a8ace';
const $=id=>document.getElementById(id);
const state={data:null,dataset:1,query:'1,0,0',shift:0,page:0,filtered:[],dirty:false};
const escapeHTML=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function gcd(a,b){a=a<0n?-a:a;while(b){[a,b]=[b,a%b];}return a;}
function fraction(value){const [a,b='1']=String(value).split('/');return normalize([BigInt(a),BigInt(b)]);}
function normalize([a,b]){if(!b)throw Error('Zero denominator');if(b<0n){a=-a;b=-b;}const g=gcd(a,b);return[a/g,b/g];}
function add([a,b],[c,d]){return normalize([a*d+c*b,b*d]);}
function multiply([a,b],[c,d]){return normalize([a*c,b*d]);}
function textFraction([a,b]){return b===1n?String(a):`${a}/${b}`;}
function inner(a,b){return textFraction(a.reduce((v,x,i)=>add(v,multiply(fraction(x),fraction(b[i]))),[0n,1n]));}
function asNumber(value){const[a,b]=fraction(value);return Number(a)/Number(b);}
function composition(q){return q.map((n,i)=>n?`<span class="module ${['a','b','c'][i]}">${n>1?n+'×':''}${'ABC'[i]}</span>`:'').join(' ');}
function queryLabel(q){return q.map((n,i)=>n?`${n>1?n+'×':''}${'ABC'[i]}`:'').filter(Boolean).join(' + ');}
function dataset(){return state.data.inputs.datasets[state.dataset-1];}
function current(){return state.data.results.records[(state.dataset-1)*26+state.data.inputs.queries.findIndex(q=>q.join(',')===state.query)];}
function coefficients(){const r=current();return r.baseline_coefficients.map((x,i)=>textFraction(add(fraction(x),multiply(fraction(r.null_direction?.[i]??0),fraction(state.shift)))));}
function setView(view){if(!['witness','cohort','methods'].includes(view))view='witness';document.querySelectorAll('.view').forEach(el=>el.hidden=el.id!==view);document.querySelectorAll('[data-view]').forEach(el=>{if(el.dataset.view===view)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');});if(view==='cohort')renderCohort();}
function renderWitness(){
 const d=dataset(),r=current(),coeff=coefficients();
 $('dataset-id').value=state.dataset;$('target').value=state.query;
 $('case-title').textContent=`Dataset ${d.id} · ${d.family.replaceAll('-',' ')} · world ${d.world}`;
 $('case-identity').textContent=`Design ${d.design_id} / record ${r.id} / rank ${r.rank} of 3`;
 $('training-rows').innerHTML=d.observations.map(o=>`<div class="sum-row"><div>${composition(o.counts)}</div><span class="sum-value">= ${escapeHTML(o.t1-o.t0)}</span></div>`).join('');
 $('paired-table').innerHTML=`<table><caption>Authored potential outcomes, arbitrary response units</caption><thead><tr><th>Counts (A,B,C)</th><th>Y(0)</th><th>Y(1)</th></tr></thead><tbody>${d.observations.map(o=>`<tr><td>${o.counts.join(', ')}</td><td>${o.t0}</td><td>${o.t1}</td></tr>`).join('')}</tbody></table>`;
 const scale=Math.max(10,...coeff.map(x=>Math.abs(asNumber(x))));
 $('coefficient-chart').innerHTML=coeff.map((x,i)=>{const n=asNumber(x),width=Math.abs(n)/scale*50;return`<div class="coeff-row"><span class="mono">${'ABC'[i]}</span><div class="track" aria-hidden="true"><div class="bar ${n<0?'negative':''}" style="left:${n<0?50-width:50}%;width:${width}%"></div></div><span class="mono">${escapeHTML(x)}</span></div>`;}).join('')+`<p class="coefficient-key">Module effects · arbitrary response units · centered at 0<br>Display extent −${scale} to ${scale}; numerical values are exact.</p>`;
 $('shift').value=state.shift;$('shift').disabled=r.determined||state.dirty;$('shift-label').value=String(state.shift);
 $('shift-description').textContent=r.determined?'No target-changing null direction exists. The displayed canonical module fit can still be nonunique when rank is below 3.':'All training sums are preserved for any real shift. The slider shows 11 examples, not uncertainty bounds.';
 $('target-composition').innerHTML=composition(r.query);
 $('target-effect').value=inner(r.query,coeff);
 $('target-verdict').textContent=r.determined?'Determined by the training sums':'Ambiguous beyond the training sums';
 $('target-caveat').textContent=r.determined?'Every compatible additive explanation gives this target effect. Individual module effects need not all be determined.':'A point fit exists, but the target changes across equally compatible explanations. No finite uncertainty bounds are implied.';
 $('proof-title').textContent=r.determined?'A certificate for this target.':'A witness to the missing information.';
 $('proof-description').textContent=r.determined?'The target counts are a linear combination of observed compositions. Apply the same weights to their aggregate effects.':'This hidden direction changes the requested effect while changing none of the observed sums. One exact fit is insufficient to choose between these explanations.';
 $('proof-math').textContent=r.determined?`Aᵀλ = q  ·  λ = [${r.certificate.join(', ')}]  ·  λ·d = ${r.determined_effect}`:`A·h = 0  ·  h = [${r.null_direction.join(', ')}]  ·  q·h = ${inner(r.query,r.null_direction)}  ·  δ(s) = δ₀ + s·h`;
 $('gate-table').innerHTML=[
 ['Presence only',r.presence_accept,r.determined?'Target types appear; presence alone gives no uniqueness proof.':'Target type exposure does not resolve the shared sum.'],
 ['Full rank',r.full_rank_accept,r.rank===3?'All three module effects are determined.':r.determined?'Rejects this valid target because other coefficients remain ambiguous.':'Rejects because the full module vector is not determined.'],
 ['Query certificate',r.determined,r.determined?'Returns exact weights certifying this particular target.':'Returns two compatible explanations with different target effects.']
 ].map(([name,accept,meaning])=>`<tr><td>${name}</td><td>${accept?'Release':'Withhold'}</td><td>${meaning}</td></tr>`).join('');
 $('export-case').disabled=state.dirty;$('target').disabled=state.dirty;
}
function loadCase(id,q=state.query){state.dataset=id;state.query=q;state.shift=0;state.dirty=false;$('input-message').textContent='';renderWitness();}
function caseExport(){const d=dataset(),r=current(),coeff=coefficients();return{
 schema:'composition-witness-export-v1',mode:'saved rational audit with browser interpolation',
 dataset:d,record:r,browser:{shift:state.shift,coefficients:coeff,
 training_effects:d.observations.map(o=>inner(o.counts,coeff)),target_effect:inner(r.query,coeff)},
 hashes:{payload_sha256:PAYLOAD_SHA,study_file_sha256:state.data.validation.study_file_sha256,...state.data.results.seal.files},
 sources:{paper:'https://proceedings.mlr.press/v275/pruthi25a.html',upstream_commit:'c75c0ff0ba5ae4c6e5e452ed42bc7af3d1b33887'},
 limits:'Authored noiseless linear additive model; illustrative compatible explanation, not confidence bounds or live inference.'};}
function download(name,text,type){const blob=new Blob([text],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
function filteredRecords(){const search=$('search').value.trim().toLowerCase(),filter=$('filter').value;return state.data.results.records.filter(r=>{
 const matches=({'all':true,'false-assurance':r.presence_accept&&!r.determined,'unnecessary':!r.full_rank_accept&&r.determined,'determined':r.determined,'ambiguous':!r.determined,'lucky':!r.determined&&!r.baseline_wrong,'wrong':r.baseline_wrong})[filter];
 return matches&&(!search||`${r.dataset_id} ${r.family} ${queryLabel(r.query)}`.toLowerCase().includes(search));
 });}
function renderCohort(){
 state.filtered=filteredRecords();const pages=Math.max(1,Math.ceil(state.filtered.length/12));state.page=Math.min(state.page,pages-1);
 $('cohort-count').textContent=`${state.filtered.length.toLocaleString()} matching cases of 1,950`;
 const rows=state.filtered.slice(state.page*12,(state.page+1)*12);
 $('cohort-table').innerHTML=rows.length?`<table><caption>Exact saved decisions; open a row to inspect its certificate or witness</caption><thead><tr><th>Record / dataset</th><th>Family / target</th><th>Target status</th><th>Presence</th><th>Full rank</th><th>Point fit / truth</th><th>Inspect</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${r.id} / ${r.dataset_id}</td><td>${r.family}<br>${queryLabel(r.query)}</td><td>${r.determined?'Determined':'Ambiguous'}</td><td>${r.presence_accept?'Release':'Withhold'}</td><td>${r.full_rank_accept?'Release':'Withhold'}</td><td>${r.baseline_prediction} / ${r.truth_effect}</td><td><button class="table-link" data-record="${r.id}" aria-label="Open record ${r.id}">Open</button></td></tr>`).join('')}</tbody></table>`:'<h2>No matching cases.</h2><p>Clear the search or choose another decision filter.</p>';
 $('previous').disabled=state.page===0;$('next').disabled=state.page>=pages-1;$('page-label').textContent=`Page ${state.page+1} of ${pages}`;$('export-cohort').disabled=!rows.length;
}
function exportCSV(){const columns=['id','dataset_id','design_id','family','world','query','rank','determined','presence_accept','full_rank_accept','baseline_prediction','truth_effect','baseline_wrong'];const quote=x=>'"'+String(x).replaceAll('"','""')+'"';const rows=state.filtered.map(r=>columns.map(k=>quote(k==='query'?r.query.join(';'):r[k])).join(','));download('composition-witness-filtered.csv',[columns.join(','),...rows].join('\r\n')+'\r\n','text/csv');}
async function start(){
 $('failure').hidden=true;$('status').hidden=false;$('application').hidden=true;
 try{
 const response=await fetch('study.json',{cache:'no-store'});if(!response.ok)throw Error(`Evidence request returned HTTP ${response.status}.`);
 const bytes=await response.arrayBuffer();const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');if(hash!==PAYLOAD_SHA)throw Error('The evidence checksum does not match this release.');
 const data=JSON.parse(new TextDecoder().decode(bytes));if(data.results?.records?.length!==1950||data.inputs?.datasets?.length!==75)throw Error('The saved cohort has an unexpected shape.');
 state.data=data;
 $('target').innerHTML=data.inputs.queries.map(q=>`<option value="${q.join(',')}">${queryLabel(q)}</option>`).join('');
 const hashes={...data.results.seal.files,'results/study.json':data.validation.study_file_sha256,'website/study.json':PAYLOAD_SHA};
 $('hashes').innerHTML=Object.entries(hashes).map(([path,sha])=>`<dt>${escapeHTML(path)}</dt><dd>${sha}</dd>`).join('');
 loadCase(state.dataset);$('application').hidden=false;setView(location.hash.slice(1));
 }catch(error){$('failure-message').textContent=error.message+' Retry after the connection or release is restored.';$('failure').hidden=false;}
 finally{$('status').hidden=true;}
}
document.querySelectorAll('[data-view]').forEach(button=>button.addEventListener('click',()=>{location.hash=button.dataset.view;}));
window.addEventListener('hashchange',()=>{if(state.data)setView(location.hash.slice(1));});
$('retry').addEventListener('click',start);
$('case-form').addEventListener('submit',event=>{event.preventDefault();const id=Number($('dataset-id').value);if(!Number.isInteger(id)||id<1||id>75){$('input-message').textContent='Enter a saved dataset number from 1 to 75.';return;}loadCase(id);});
$('dataset-id').addEventListener('input',()=>{state.dirty=true;$('input-message').textContent='Load the entered dataset before changing or exporting its witness.';$('export-case').disabled=true;$('target').disabled=true;$('shift').disabled=true;});
$('target').addEventListener('change',()=>{state.query=$('target').value;state.shift=0;renderWitness();});
$('shift').addEventListener('input',()=>{state.shift=Number($('shift').value);renderWitness();});
$('export-case').addEventListener('click',()=>{if(!state.dirty)download(`composition-witness-record-${current().id}-shift-${state.shift}.json`,JSON.stringify(caseExport(),null,2)+'\n','application/json');});
$('filter').addEventListener('change',()=>{state.page=0;renderCohort();});$('search').addEventListener('input',()=>{state.page=0;renderCohort();});
$('previous').addEventListener('click',()=>{state.page--;renderCohort();});$('next').addEventListener('click',()=>{state.page++;renderCohort();});
$('cohort-table').addEventListener('click',event=>{const button=event.target.closest('[data-record]');if(!button)return;const r=state.data.results.records[Number(button.dataset.record)-1];loadCase(r.dataset_id,r.query.join(','));location.hash='witness';setView('witness');$('dataset-id').focus();});
$('export-cohort').addEventListener('click',exportCSV);
start();
