// Affichage par lots et limites du journal. Remplace les données de l'espace de recette par des fiches fictives.
async function verifyHistory() {
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const $=id=>document.getElementById(id);
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const DAY=864e5,base=Date.now()-DAY;
  const fake=(n,offset=0)=>Array.from({length:n},(_,i)=>{
    const start=base-Math.floor((i+offset)/3)*DAY-((i+offset)%3)*5*3600e3;
    return {...originFields(start),id:'fictif-'+(i+offset),start,end:start+45*60e3,active:false,approx:false,
      side:i%2?'Gauche':'Droite',pain:String(i%11),symptoms:'Note fictive '+(i+offset),treatment:'',relief:''};
  });
  const empty={library:[],doses:[]};
  check(await commit(fake(9000),Object.create(null),empty,[]),'Préparer 9 000 fiches');
  home();
  check(!$('capacity').hidden&&$('capacity').textContent.includes('9'),'Avertissement à 90 % de la limite');
  check($('history').children.length===PAGE,'Premier lot de 30 fiches');
  check(!$('more-history').hidden&&$('more-history').textContent.includes('30 fiches sur'),'Bouton Afficher plus');
  $('agenda').click();$('more-history').click();
  check($('history').children.length===2*PAGE&&document.activeElement===$('history').children[PAGE],'Lot suivant et focus');
  $('side-filter').value='Gauche';historyList();
  check($('history').children.length===PAGE&&[...$('history').children].every(b=>b.textContent.includes('Gauche')),'Filtre conservé, pagination réinitialisée');
  check($('more-history').textContent.endsWith('sur '+counter.format(4500)),'Total filtré complet');
  $('side-filter').value='';historyList();
  $('query').value='Note fictive 8999';historyList();
  check($('history').children.length===1&&$('more-history').hidden,'Recherche sur toutes les fiches');
  $('query').value='';historyList();
  check(await commit(fake(10000),Object.create(null),empty,[]),'Préparer 10 000 fiches');
  const before=readStored();
  check(!await commit([...records,...fake(1,20000)]),'Refus au-delà de 10 000 fiches');
  check($('status').textContent.startsWith('Limite de '+counter.format(10000)+' crises'),'Message explicite de limite');
  check(readStored()===before,'Journal inchangé après refus');
  const doses=Array.from({length:65},(_,i)=>({id:'prise-'+i,name:'Traitement fictif',kind:'Crise',at:base-i*36e5,amount:'',unit:'',outcome:'',delay:'',link:i?'':'fictif-0'}));
  check(await commit(fake(10),Object.create(null),{library:[],doses},[]),'Préparer 65 prises');
  home();renderMeds();
  check($('dose-list').children.length===PAGE&&!$('more-doses').hidden,'Premier lot de prises');
  $('more-doses').click();$('more-doses').click();
  check($('dose-list').children.length===65&&$('more-doses').hidden,'Toutes les prises après deux lots');
  check($('capacity').hidden,'Pas d’avertissement sous 90 %');
  check(await commit([],Object.create(null),empty,[]),'Nettoyage');
  home();
  return 'Lots de 30, avertissement et limite explicite';
}
