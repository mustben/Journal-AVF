// Widget « Crise en cours » : appel de startFromWidget. Vide le journal de l'espace de recette.
async function verifyWidget() {
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const $=id=>document.getElementById(id);
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const empty={library:[],doses:[]};
  check(await commit([],Object.create(null),empty,[]),'Vider le journal de recette');
  $('consult').click();

  // Journal vide : un appui crée une crise active à l'heure de l'appui.
  const tap=Date.now()-2000;
  check(await startFromWidget(tap)===true,'Début créé');
  check(records.length===1&&current()?.start===tap,'Heure de l’appui conservée');
  check(!$('home').hidden&&$('start').textContent.includes('Terminer'),'Écran Suivi avec la crise en cours');
  check(!$('undo').hidden&&$('status').textContent.includes('widget'),'Annulation proposée');
  check(parseJournal(JSON.parse(readStored())).records.length===1,'Écrit dans le stockage');

  // Deuxième appui : rien ne change.
  const before=readStored();
  check(await startFromWidget(Date.now())===false,'Pas de deuxième crise');
  check(readStored()===before&&records.length===1&&current(),'Crise en cours inchangée');
  check($('status').textContent.includes('déjà en cours'),'Message crise déjà en cours');

  // Annulation : le journal redevient vide.
  check(await commit([]),'Vider');
  check(await startFromWidget(Date.now()-500)===true,'Nouveau début');
  await $('undo').onclick();
  check(records.length===0&&!current(),'Annulation du début');
  check($('status').textContent.includes('annulé'),'Message d’annulation');

  // Annulation refusée si le journal a changé entre-temps.
  check(await startFromWidget(Date.now())===true,'Début pour annulation refusée');
  const undo=$('undo').onclick;
  const r=current();
  check(await commit(records.map(x=>x===r?{...x,side:'Gauche'}:x)),'Modifier la crise');
  await undo();
  check(records.length===1&&$('status').textContent.includes('impossible'),'Annulation refusée après modification');
  check(await commit([]),'Vider');

  // Heure invalide, future ou trop ancienne : on prend l'heure actuelle.
  for(const bad of [NaN,-1,Date.now()+60000,Date.now()-120000,'1']){
    const t0=Date.now();
    check(await startFromWidget(bad)===true,'Début avec heure '+String(bad));
    check(current().start>=t0&&current().start<=Date.now(),'Heure remplacée pour '+String(bad));
    check(await commit([]),'Vider');
  }

  // Double appel simultané : une seule fiche.
  const both=await Promise.all([startFromWidget(Date.now()),startFromWidget(Date.now())]);
  check(both.filter(Boolean).length===1&&records.length===1,'Double appui : une seule crise');
  check(await commit([]),'Vider');

  // Stockage bloqué : rien n'est écrit, le lien de secours a le focus.
  blocked=true;
  try{
    check(await startFromWidget(Date.now())===false&&records.length===0,'Stockage bloqué : aucune écriture');
    check(document.activeElement===$('rescue-link'),'Focus sur le lien de secours');
  }finally{blocked=false}
  home();tell();
  return true;
}
