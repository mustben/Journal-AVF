// Run only on a disposable journal containing one active crisis.
async function verifyTreatments(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(v,msg)=>{if(!v)throw Error(msg)};
  const event={preventDefault(){}};
  const original=records;
  const empty={library:[],doses:[]};
  const fits=()=>check(document.documentElement.scrollWidth<=innerWidth,'overflow '+document.querySelector('main > section:not([hidden])').id);
  tick();check($('last-attack').textContent.split(':').length===3,'timer');
  $('quick-dose').click();
  check($('linked').value===current().id,'link');
  $('drug').value='Favori fictif';
  $('amount').value='2';$('unit').value='unités';
  $('outcome').value='Partiel';$('delay').value='12';$('star').checked=true;
  fits();
  await $('dose-form').onsubmit(event);
  check(treatments.doses.length===1&&treatments.library.length===1,'first dose');
  $('quick-dose').click();$('favorites').firstChild.click();
  check($('drug').value==='Favori fictif'&&$('linked').value===current().id,'preset');
  await $('dose-form').onsubmit(event);
  check(treatments.doses.length===2&&current(),'two doses');
  $('therapy').click();
  await $('library').querySelector('[data-archive]').onclick();
  check(!$('favorites').children.length&&treatments.library[0].archived,'archive');
  fits();
  const confirmBefore=window.confirm;
  try{
    window.confirm=()=>true;
    $('dose-list').firstChild.click();
    await $('delete-dose').onclick();
    check(treatments.doses.length===1,'delete');
    await $('undo').onclick();
    check(treatments.doses.length===2,'undo');
    openEdit(current());await $('remove').onclick();
    check(!records.length&&treatments.doses.every(d=>!d.link),'detach');
    await $('undo').onclick();
    check(current()&&treatments.doses.every(d=>d.link===current().id),'reattach');
  }finally{window.confirm=confirmBefore}
  $('agenda').click();$('query').value='fictif';historyList();
  check($('history').querySelector('button'),'search treatment');
  $('min-pain').value='4';historyList();
  check(!$('history').querySelector('button'),'exclude missing pain');
  $('reset-filter').click();fits();
  $('consult').click();fits();
  check($('insights').querySelectorAll('.year-row').length===12,'heatmap');
  const metric=$('insights').querySelector('select');
  metric.value='median';metric.onchange();
  check($('insights').querySelector('.scrollchart').textContent.includes('Non renseigné'),'missing days');
  check(summarize([{start:0,end:60000,pain:'0'},{start:0,end:180000,pain:''},{start:0,end:null,pain:'8'}]).median===2,'median');
  const chart=$('insights').querySelectorAll('select')[1];
  chart.value='3';chart.onchange();
  check(chart.parentElement.textContent.includes('Favori fictif')&&chart.parentElement.querySelector('strong').textContent==='2','dose totals');
  $('pdf-tab').click();$('detail-toggle').click();
  check(!document.querySelector('.paper').textContent.includes('Favori fictif'),'privacy');
  $('notes-toggle').click();
  check(!paper.textContent.includes('Favori fictif'),'independent notes');
  $('drug-toggle').click();
  check(paper.textContent.includes('Favori fictif'),'consented details');
  const pass='recette-fictive-123';
  const file=await protect(journalPayload(records,calmDays),pass);
  check(await commit([],{},empty),'clear test');
  const dt=new DataTransfer();
  dt.items.add(new File([JSON.stringify(file)],'test.avf'));
  for(let i=0;i<2;i++){
    $('restoreFile').files=dt.files;$('pass').value=pass;
    await $('restore').onclick();await $('apply-restore').onclick();
    check(treatments.doses.length===2&&treatments.doses[0].delay==='12'&&current().id===original[0].id,'restore');
  }
  check(parseJournal({version:2,records:original,calm:{}}).meds.doses.length===0,'legacy');
  check(!window.__errs.length,window.__errs.join(','));
  home();return true;
}
