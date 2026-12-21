// Glissements entre les écrans. N'écrit rien dans le journal.
async function verifyNavigation(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const before=readStored();
  const shown=()=>['home','dates','meds','report','settings','edit'].find(id=>!$(id).hidden);
  const touch=(type,points,changed,target)=>{
    const make=([x,y],i)=>new Touch({identifier:i,target,clientX:x,clientY:y});
    target.dispatchEvent(new TouchEvent(type,{bubbles:true,touches:points.map(make),changedTouches:changed.map(make)}));
  };
  const drag=(dx,dy=0,target=document.querySelector('main'))=>{
    touch('touchstart',[[200,300]],[[200,300]],target);
    touch('touchend',[],[[200+dx,300+dy]],target);
  };
  const same=(message,run)=>{const page=shown();run();check(shown()===page,message)};
  home();
  same('Pas d’écran avant Suivi',()=>drag(150));
  for(const page of ['dates','meds','report','settings']){drag(-150);check(shown()===page,'Vers la gauche : '+page)}
  same('Pas d’écran après Réglages',()=>drag(-150));
  for(const page of ['report','meds','dates','home']){drag(150);check(shown()===page,'Vers la droite : '+page)}

  same('Geste trop court',()=>drag(-40));
  same('Défilement vertical',()=>drag(-80,200));
  same('Geste en diagonale',()=>drag(-120,90));
  same('Geste annulé par le système',()=>{
    const main=document.querySelector('main');
    touch('touchstart',[[200,300]],[[200,300]],main);touch('touchcancel',[],[[200,300]],main);touch('touchend',[],[[20,300]],main);
  });
  same('Deux doigts',()=>{
    const main=document.querySelector('main');
    touch('touchstart',[[200,300],[250,300]],[[250,300]],main);touch('touchend',[],[[20,300]],main);
  });
  $('agenda').click();
  same('Geste dans un champ',()=>drag(-150,0,$('query')));

  // Rien n'est perdu : ces états ne se quittent qu'avec un bouton.
  openEdit();$('symptoms').value='brouillon fictif';
  same('Fiche ouverte',()=>drag(-150));check($('symptoms').value==='brouillon fictif','Brouillon conservé');
  $('therapy').click();editDose();same('Prise ouverte',()=>drag(-150));
  $('therapy').click();$('fav-name').value='fictif';same('Favori en saisie',()=>drag(-150));
  $('agenda').click();drag(150);check(shown()==='home','Un favori non enregistré ne bloque pas les autres écrans');
  $('consult').click();$('visits-tab').click();editVisit();same('Rendez-vous ouvert',()=>drag(-150));
  $('consult').click();$('pdf-tab').click();$('notes-toggle').click();same('Partage choisi',()=>drag(-150));
  window.finishExport();
  $('prefs').click();$('pass').value='phrase fictive';
  same('Phrase de passe saisie',()=>drag(150));check($('pass').value==='phrase fictive','Phrase conservée');
  clearPass();
  const files=new DataTransfer();files.items.add(new File(['fictif'],'fictif.avf'));$('restoreFile').files=files.files;
  same('Sauvegarde choisie',()=>drag(150));check($('restoreFile').files.length===1,'Fichier conservé');
  $('restoreFile').value='';$('restore-panel').hidden=false;same('Restauration en cours',()=>drag(150));cancelRestore();
  drag(150);check(shown()==='report','Geste de nouveau actif');
  check(readStored()===before,'Journal inchangé');
  home();check(!window.__errs.length,window.__errs.join(','));
  return true;
}
