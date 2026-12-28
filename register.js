const regEl=id=>document.getElementById(id),regEsc=s=>String(s||'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
let viewMode=0,regPage=0,filtered=[]
const byUid=new Map(watch.map(r=>[r.uid,r]))
const auditRows=screening.map(r=>({...r,...byUid.get(r.uid)}))
document.querySelectorAll('.metrics button').forEach((el,i)=>el.dataset.view=[0,1,3,2][i])
regFlag.innerHTML='<option value="">All statuses</option>'+[...new Set(auditRows.map(r=>r.status))].sort().map(x=>'<option>'+regEsc(x)+'</option>').join('')
function setView(m){
 viewMode=m;regSearch.value=regPerson.value=regFlag.value=regYear.value=''
 regFlag.innerHTML='<option value="">All statuses</option>'+[...new Set((m===4?watch:m===3?watch.filter(r=>latestIds.includes(r.uid)):auditRows).map(r=>r.status))].sort().map(x=>'<option>'+regEsc(x)+'</option>').join('')
 regFlag.hidden=m!==2&&m!==3&&m!==4;regPage=0
 document.querySelectorAll('.metrics button').forEach((el,i)=>{el.classList.toggle('active',+el.dataset.view===m);el.setAttribute('aria-pressed',+el.dataset.view===m)})
 regHint.textContent=['Six deadlines fall on 31 December 2026. A missed deadline needs positive evidence before scoring.','These entries need a clearer test or a firmer commitment before scoring.','Original 1,154 excerpts. Screening labels are provisional.','Four new speakers. Three scheduled forecasts include two sides of the same wager. One claim needs clearer criteria.','All 36 records, including the unconfirmed IPO report.'][m]
 renderReg()
}
function renderReg(){
 filtered=(viewMode===4?watch:viewMode===2?auditRows:viewMode===3?watch.filter(r=>latestIds.includes(r.uid)):watch.filter(r=>r.status===(viewMode?'Needs protocol':'Scheduled'))).filter(r=>(!regPerson.value||regPerson.value===r.speaker)&&(!regFlag.value||regFlag.value===r.status)&&(!regYear.value||r.deadline?.startsWith(regYear.value))&&[r.speaker,r.title,r.excerpt,r.test,r.reason,r.status,r.index].join(' ').toLowerCase().includes(regSearch.value.trim().toLowerCase()))
 regCount.textContent=filtered.length.toLocaleString('en-US')+' records'
 registerList.innerHTML=filtered.slice(regPage*20,regPage*20+20).map(r=>`<details><summary><span>${r.deadline||'Undated'}<small>Deadline</small></span><span>${regEsc(r.speaker)}<small>${r.made}</small></span><b>${regEsc(r.title||r.excerpt)}</b><span class="badge">${regEsc(r.status)}</span></summary>
 ${r.test?'<p><b>'+(r.review?'Review from '+r.review:'No deadline specified')+'</b> · Registered '+r.registered+' · v'+r.version+'</p><label>Decision rule</label><p>'+regEsc(r.test)+'</p><label>Evidence required</label><p>'+regEsc(r.proof)+'</p><small>Insufficient or conflicting evidence keeps this open. Only confirmed outcomes count.</small>':'<p>'+regEsc(r.reason)+'</p>'}
 <blockquote>${regEsc(r.excerpt)}</blockquote><small>Published ${r.made} · ${regEsc(r.locator)}${r.origin?' · Secondary extract, verify against the original before scoring':''}</small>
 ${links([r.origin,r.source].filter(Boolean))}</details>`).join('')||'<p>No matching records. Try another deadline or reset the filters.</p>'
 regPaging.hidden=filtered.length<=20;regPaging.style.display=filtered.length<=20?'none':'flex'
 regPages.textContent=(regPage+1)+' / '+Math.ceil(filtered.length/20);prevReg.disabled=!regPage;nextReg.disabled=(regPage+1)*20>=filtered.length
}
function exportView(){
 let cols=['uid','speaker','made','registered','version','deadline','review','status','title','test','proof','reason','excerpt','source','origin','locator']
 let raw=[cols,...filtered.map(r=>cols.map(c=>r[c]||''))].map(a=>a.map(v=>'"'+String(v).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n')
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+raw],{type:'text/csv'}));a.download='on-record-forecasts.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
for(const el of [regPerson,regFlag,regYear,regSearch])el.addEventListener('input',()=>{regPage=0;renderReg()})

const tabs=[...document.querySelectorAll('nav button[data-page]')]
function goPage(k){if(location.hash==='#'+k)routeReg();else location.hash=k}
for(const t of tabs)t.onclick=()=>goPage(t.dataset.page)
function routeReg(){
 const [key,part]=location.hash.slice(1).split('/')
 const active=tabs.find(t=>t.dataset.page===key)||tabs[0],page=active.dataset.page
 panel.close();content.replaceChildren();reader.replaceChildren()
 for(const t of tabs){t.classList.toggle('on',t===active);if(t===active)t.setAttribute('aria-current','page');else t.removeAttribute('aria-current')}
 document.title=active.textContent+' | On Record'
 rankingsPage.hidden=page!=='rankings';registry.hidden=page!=='forecasts';reader.hidden=!rankingsPage.hidden||!registry.hidden
 if(!registry.hidden){
 const person=watch.find(r=>latestIds.includes(r.uid)&&r.speaker.toLowerCase().replaceAll(' ','-')===part)
 setView(person?4:part==='latest'?3:0)
 if(person){regPerson.value=person.speaker;renderReg();registerList.querySelector('details').open=true}
 }
 if(!reader.hidden){
 renderingPage=true
 try{({history:()=>historyView(ids.includes(part)?part:''),methodology:method,coverage:coverageView,submit:submitView})[page]()}finally{renderingPage=false}
 }
 scrollTo(0,0)
}
window.addEventListener('hashchange',routeReg)
routeReg()
