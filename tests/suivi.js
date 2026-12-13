async function suivi(stage) {
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const get=id=>document.getElementById(id);
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  if(stage==='dashboard'){
    check(get('week-count')?.textContent==='1','Le suivi doit compter la crise de la semaine');
    check(get('week-pain').textContent==='8/10','Moyenne de l’intensité renseignée');
    check(get('week-duration').textContent==='30 min','Moyenne de durée renseignée');
    check(get('week-bars').children.length===7 && get('week-bars').lastElementChild.textContent.includes('1'),'Graphique des sept jours avec la crise du jour');
    check(get('last-attack').textContent!=='Aucune crise enregistrée','Repère de dernière crise');
    check(get('history').textContent.includes('Œil qui pleure'),'Résumé des symptômes dans l’historique');
    get('consult').click();check(!get('report').hidden&&get('consult').getAttribute('aria-current')==='page','Onglet Consultation actif');
    get('prefs').click();check(!get('settings').hidden,'Onglet Sauvegardes');
    get('follow').click();check(!get('home').hidden,'Retour à Suivi');
  }
  if(stage==='entry'){
    get('past').click();
    check(get('pain').value===''&&!document.querySelector('#pain-choices [aria-pressed=true]'),'Intensité non renseignée par défaut');
    check(document.querySelector('[data-side="Gauche"]'),'Côté sélectionnable sans ouvrir un menu');
    document.querySelector('[data-side="Gauche"]').click();
    document.querySelector('[data-pain="0"]').click();
    document.querySelector('[data-pain="0"]').click();
    check(get('pain').value==='','Intensité facultative, choix annulable');
    document.querySelector('[data-pain="0"]').click();
    document.querySelector('[data-symptom="Nez bouché"]').click();
    get('symptoms').value='Note libre';
    await get('entry').onsubmit(new Event('submit',{cancelable:true}));
    check(get('history').textContent.includes('0/10')&&get('history').textContent.includes('Gauche'),'Intensité 0 et côté enregistrés');
    check(get('history').textContent.includes('Nez bouché')&&get('history').textContent.includes('Note libre'),'Symptôme et note conservés');
    get('history').querySelector('button').click();
    check(get('symptoms').value==='Note libre','Réédition de la note sans duplication du symptôme');
    check(document.querySelector('[data-symptom="Nez bouché"]').getAttribute('aria-pressed')==='true','Symptôme restauré dans sa puce');
  }
  if(stage==='legacy'){
    await commit([{...create(Date.now(),false),symptoms:'Nez bouché\nNote historique\nNez bouché'}]);
    home();get('history').querySelector('button').click();
    document.querySelector('[data-symptom="Agitation"]').click();
    await get('entry').onsubmit(new Event('submit',{cancelable:true}));
    check(records[0].symptoms==='Nez bouché\nNote historique\nNez bouché\nAgitation','La modification doit préserver les lignes existantes et leur ordre');
  }
  if(stage==='midnight'){
    const RealDate=Date, now=new RealDate(), originalDay=day(now.getTime());
    const oldest=new RealDate(now);oldest.setHours(12,0,0,0);oldest.setDate(oldest.getDate()-6);
    await commit([create(oldest.getTime(),false)]);home();
    check(get('week-count').textContent==='1','La plus ancienne journée fait partie du suivi initial');
    const tomorrow=new RealDate(now);tomorrow.setDate(tomorrow.getDate()+1);
    try{
      window.Date=class extends RealDate{constructor(...args){super(...(args.length?args:[tomorrow.getTime()]));}static now(){return tomorrow.getTime();}};
      check(day(Date.now())!==originalDay,'L’horloge de test doit changer de jour');
      window.dispatchEvent(new Event('focus'));
      check(get('week-count').textContent==='0','Le retour au premier plan doit actualiser la période sans changer d’écran');
    } finally {window.Date=RealDate;}
  }
  return stage;
}
