const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
function go(name){$$('.panel,.step').forEach(x=>x.classList.remove('active'));$('#'+name).classList.add('active');$('[data-step="'+name+'"]').classList.add('active');if(name==='track')loadTrack()}
$$('[data-step]').forEach(b=>b.onclick=()=>go(b.dataset.step));$$('[data-go]').forEach(b=>b.onclick=()=>go(b.dataset.go));

const fileInput=$('#offerFile'), dropZone=$('#dropZone');
$('#chooseFile').onclick=()=>fileInput.click();
fileInput.onchange=()=>{$('#fileName').textContent=fileInput.files[0]?.name||''};
['dragenter','dragover'].forEach(e=>dropZone.addEventListener(e,x=>{x.preventDefault();dropZone.classList.add('drag')}));
['dragleave','drop'].forEach(e=>dropZone.addEventListener(e,x=>{x.preventDefault();dropZone.classList.remove('drag')}));
dropZone.addEventListener('drop',e=>{if(e.dataTransfer.files.length){fileInput.files=e.dataTransfer.files;$('#fileName').textContent=fileInput.files[0].name}});

function fillReview(d){['student_name','university','programme','accept_deadline','deposit_deadline','notes'].forEach(k=>$('#'+k).value=d[k]||'');go('review')}

$('#extractBtn').onclick=async()=>{
  const text=$('#offerText').value.trim(); if(!text)return alert('Paste Offer text first.');
  const r=await fetch('/api/extract',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
  const d=await r.json(); if(!r.ok)return alert(d.error||'Extraction failed');
  ['student_name','university','programme','accept_deadline','deposit_deadline','notes'].forEach(k=>$('#'+k).value=d[k]||'');
  go('review');
};

$('#saveBtn').onclick=async()=>{
  const payload={review_confirmed:true};
  ['student_name','university','programme','accept_deadline','deposit_deadline','notes'].forEach(k=>payload[k]=$('#'+k).value);
  const r=await fetch('/api/offers',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const d=await r.json(); if(!r.ok)return alert(d.error||'Save failed');
  $('#offerText').value=''; fileInput.value=''; $('#fileName').textContent=''; go('track');
};

async function patch(id,kind,body){const r=await fetch('/api/offers/'+id+'/'+kind,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});if(!r.ok){const d=await r.json();alert(d.error||'Update failed')}await loadTrack()}
window.setStatus=(id,kind,value)=>patch(id,kind,{status:value});
window.finalChoice=(id,selected)=>patch(id,'final-choice',{selected});

function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function loadTrack(){
  const [or,rr]=await Promise.all([fetch('/api/offers'),fetch('/api/reminders')]); const offers=await or.json(), reminders=await rr.json();
  $('#reminders').innerHTML=reminders.map(r=>'<div class="reminder">⏰ '+esc(r.student_name)+' · '+esc(r.kind)+' deadline in '+r.days_remaining+' day(s) — '+esc(r.deadline)+'</div>').join('');
  const groups={}; offers.forEach(o=>(groups[o.student_name]??=[]).push(o));
  $('#offers').innerHTML=Object.entries(groups).map(([student,rows])=>'<section class="student"><h2>'+esc(student)+'</h2>'+rows.map(o=>`
    <div class="offer">
      <div class="offer-top"><div><h3>${esc(o.university)} · ${esc(o.programme)}</h3><span class="muted">Accept: ${esc(o.accept_deadline||'TBC')} · Deposit: ${esc(o.deposit_deadline||'TBC')}</span></div><div>${o.final_choice?'<span class="badge final">✓ Final Choice</span>':''}${o.refund_needed?'<span class="badge refund">↩ Refund Needed</span>':''}</div></div>
      <div class="controls">
        <select onchange="setStatus(${o.id},'acceptance',this.value)"><option value="unknown" ${o.acceptance_status==='unknown'?'selected':''}>Accept: Unknown</option><option value="pending" ${o.acceptance_status==='pending'?'selected':''}>Accept: Pending</option><option value="accepted" ${o.acceptance_status==='accepted'?'selected':''}>Accepted</option><option value="declined" ${o.acceptance_status==='declined'?'selected':''}>Declined</option></select>
        <select onchange="setStatus(${o.id},'deposit',this.value)"><option value="unknown" ${o.deposit_status==='unknown'?'selected':''}>Deposit: Unknown</option><option value="pending" ${o.deposit_status==='pending'?'selected':''}>Deposit: Pending</option><option value="paid" ${o.deposit_status==='paid'?'selected':''}>Deposit Paid</option><option value="not_required" ${o.deposit_status==='not_required'?'selected':''}>Not Required</option><option value="waived" ${o.deposit_status==='waived'?'selected':''}>Waived</option></select>
        <button onclick="finalChoice(${o.id},${!o.final_choice})">${o.final_choice?'Cancel Final Choice':'Set Final Choice'}</button>
      </div>
    </div>`).join('')+'</section>').join('') || '<p class="muted">No Offers saved yet.</p>';
}
loadTrack();
