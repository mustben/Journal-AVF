async function verifyV3(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const $=id=>document.getElementById(id), check=(ok,msg)=>{if(!ok)throw Error(msg)};
  check($('calm-date'),'Suivi des jours calmes absent');
  const today=new Date();today.setHours(12,0,0,0);
  const date=n=>{const d=new Date(today);d.setDate(d.getDate()-n);return d.getTime()};
  $('calm-date').value=day(date(1));await $('calm-action').onclick();
  check($('calm-state').textContent==='Aucune crise déclarée','Jour calme non mémorisé');
  const note='ŒIL-ROUGE-FICTIF '+('longue note de recette '.repeat(33))+'FIN-FICTIVE';
  check(await commit([{...create(date(0),false),end:date(0)+1800000,pain:'8',approx:true,symptoms:note,treatment:'MOT-TRAITEMENT-RECETTE'}]),'Création de la fiche');
  $('consult').click();$('pdf-tab').click();$('from').value=day(date(2));$('to').value=day(date(0));report();
  check($('total').textContent==='1'&&$('documented').textContent==='2'&&$('calm-total').textContent==='1'&&$('unknown-total').textContent==='1','Comptages A4 erronés');
  check($('hour-bins').children.length===24&&$('hour-bins').children[12].dataset.count==='1','Histogramme horaire erroné');
  check($('appendix').hidden,'Annexe visible par défaut');
  $('detail-toggle').click();check(!$('appendix').hidden,'Annexe non ouverte');
  const rows=$('report-table').tBodies[0];
  check(rows.textContent.includes('≈')&&!rows.textContent.includes('FIN-FICTIVE'),'Heure approximative ou exclusion par défaut');
  check(!rows.textContent.includes('MOT-TRAITEMENT-RECETTE'),'Traitement libre exposé par défaut');
  $('notes-toggle').click();check(paper.textContent.includes('FIN-FICTIVE'),'Note tronquée');
  const roundtrip=await unprotect(await protect(journalPayload(records,calmDays),'test-1234567890'),'test-1234567890');
  check(parseJournal(roundtrip).calm[day(date(1))]===true,'Jour calme absent de la sauvegarde');
  check(await commit([...records,create(date(1),false)]),'Écriture sur un jour calme');
  report();check($('calm-total').textContent==='0'&&$('documented').textContent==='2','La crise doit remplacer l’état calme');
  check(await commit(records.filter(r=>day(r.start)!==day(date(1)))),'Suppression de la crise de recette');
  report();check($('unknown-total').textContent==='2','Effacer une crise ne doit pas recréer une déclaration de jour calme');
  return true;
}
