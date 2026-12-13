// For a disposable journal with one active entry.
async function verifyVisits(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(v,m)=>{if(!v)throw Error(m)};
  const original=records;
  const old=journalPayload(records,calmDays,{library:[{name:'Exemple',id:'fav',kind:'Fond',archived:false}],doses:[]});
  const legacyPass='test-ancienne-version';
  const legacyFile=await protect(old,legacyPass);
  $('consult').click();$('visits-tab').click();$('new-visit').click();
  $('visit-title').value='Test futur';
  $('visit-when').value=local(Date.now()+864000000);
  $('questions').value='QUESTIONTEST';
  $('observations').value='PRIVE';
  await $('visit-form').onsubmit({preventDefault(){}});
  check(visits.length===1,'create');
  const legacy=parseJournal(await unprotect(legacyFile,legacyPass));
  check(legacy.meds.library.length===1&&!legacy.appointments.length,'legacy encrypted format 3');
  $('pdf-tab').click();
  const pick=$('visit-options').querySelector('input');
  check(!pick.checked,'default');
  pick.click();$('share-questions').click();
  if(!$('months').checked)$('months').click();
  check(paper.textContent.includes('QUESTIONTEST')&&!paper.textContent.includes('PRIVE')&&!paper.textContent.includes('Test futur'),'selective disclosure');
  check(paper.querySelector('.pdf-grid')&&document.documentElement.scrollWidth<=innerWidth,'calendar layout');
  window.finishExport();
  check(!$('consent').querySelector(':checked')&&$('months').checked&&!paper.textContent.includes('QUESTIONTEST'),'reset');
  const data=journalPayload(records,calmDays);
  const pass='essai-fictif-123';
  const restored=parseJournal(await unprotect(await protect(data,pass),pass));
  check(restored.appointments[0].questions==='QUESTIONTEST','encrypted visit');
  restored.records[0].pain='7';
  restored.appointments[0].title='Autre';
  $('prefs').click();
  const before=snapshot;
  previewRestore(restored);
  check($('apply-restore').disabled&&$('conflicts').children.length===2,'required choices');
  $('cancel-restore').click();
  check(before===snapshot&&records[0].pain==='','cancel');
  previewRestore(restored);
  $('conflicts').children[0].querySelector('[value=file]').click();
  $('conflicts').children[1].querySelector('[value=local]').click();
  await $('apply-restore').onclick();
  check(records[0].pain==='7'&&visits[0].title==='Test futur','mixed decisions');
  previewRestore(parseJournal([create(Date.now(),true)]));
  check($('apply-restore').disabled&&$('restore-warning').querySelector('select'),'two active records');
  cancelRestore();
  check(await commit(original),'reset');
  home();check(!window.__errs.length,window.__errs.join(','));
  return true;
}
