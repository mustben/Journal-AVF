// Glissements entre les écrans. N'écrit rien dans le journal.
async function verifyNavigation(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const before=readStored();
  const shown=()=>['home','dates','meds','report','settings','edit'].find(id=>!$(id).hidden);
  const main=document.querySelector('main'),bar=()=>JSON.stringify($('bottom').getBoundingClientRect());
  const rest=()=>{for(const a of document.getAnimations())if(a.effect.target.classList.contains('sliding'))a.finish();endSlide()};
  const touch=(type,points,changed,target)=>{
    const make=([x,y],i)=>new Touch({identifier:i,target,clientX:x,clientY:y});
    target.dispatchEvent(new TouchEvent(type,{bubbles:true,touches:points.map(make),changedTouches:changed.map(make)}));
  };
  const press=(target=main)=>touch('touchstart',[[200,300]],[[200,300]],target);
  const move=(dx,dy=0,target=main)=>touch('touchmove',[[200+dx,300+dy]],[[200+dx,300+dy]],target);
  const lift=(dx,dy=0,target=main)=>touch('touchend',[],[[200+dx,300+dy]],target);
  const drag=(dx,dy=0,target=main)=>{
    press(target);for(let i=1;i<=5;i++)move(dx*i/5,dy*i/5,target);lift(dx,dy,target);rest();
  };
  const same=(message,run)=>{const page=shown();run();check(shown()===page,message)};
  const pause=ms=>new Promise(done=>setTimeout(done,ms));
  const far=Math.round(innerWidth*.5);
  home();
  same('Pas d’écran avant Suivi',()=>drag(far));
  for(const page of ['dates','meds','report','settings']){drag(-far);check(shown()===page,'Vers la gauche : '+page)}
  same('Pas d’écran après Réglages',()=>drag(-far));
  for(const page of ['report','meds','dates','home']){drag(far);check(shown()===page,'Vers la droite : '+page)}

  // Les deux écrans suivent le doigt, côte à côte, et la barre ne bouge pas.
  const still=bar(),left=id=>$(id).getBoundingClientRect().left;
  const edge=left('home'),height=$('home').getBoundingClientRect().top;
  for(const direction of [-1,1]){
    $('agenda').click();
    const next=direction<0?'meds':'home';
    press();move(20*direction);move(110*direction);
    check(Math.abs(left('dates')-edge-100*direction)<1,'L’écran suit le doigt');
    check(Math.abs(left(next)-left('dates')+direction*innerWidth)<1,'L’écran voisin suit à côté');
    check(Math.abs($(next).getBoundingClientRect().top-height)<1,'Écran voisin à la bonne hauteur');
    check(document.documentElement.scrollWidth<=innerWidth,'La page ne s’élargit pas');
    check(bar()===still,'La barre du bas ne bouge pas pendant le geste');
    move(200*direction);await pause(120);lift(200*direction);
    check($(next==='home'?'follow':'therapy').hasAttribute('aria-current'),'Barre à jour dès que le doigt se lève');
    check(slide&&!$('dates').hidden,'L’ancien écran finit sa sortie');
    await pause(40);check(bar()===still&&document.documentElement.scrollWidth<=innerWidth,'Barre fixe pendant l’animation');
    await pause(500);
    check(!slide&&shown()===next&&$('dates').hidden,'Un seul écran à l’arrivée');
    check(!document.querySelector('.floating,.sliding')&&!$(next).style.transform&&document.querySelectorAll('header').length===1,'Aucun reste du glissement');
  }
  // Geste abandonné, lent et court : rien ne change, pas même le mois affiché.
  $('agenda').click();$('prev').click();
  const month=$('grid').textContent;
  press();move(20);move(60);await pause(120);lift(60);
  check($('grid').textContent===month,'Mois conservé pendant le retour');
  await pause(500);
  check(shown()==='dates'&&$('home').hidden&&$('grid').textContent===month,'Geste abandonné sans effet');
  press();move(60);move(-60);check($('home').hidden&&!$('meds').hidden,'Changement de sens en cours de geste');
  touch('touchcancel',[],[[140,300]],main);rest();check(shown()==='dates'&&$('meds').hidden,'Geste interrompu');
  // Un widget peut changer d'écran pendant le geste.
  press();move(-60);window.openQuick();move(-90);lift(-90);
  check(shown()==='home'&&$('meds').hidden&&$('dates').hidden&&!slide,'Le widget garde la priorité');
  // Page défilée : l'écran suivant s'ouvre en haut, avec son en-tête.
  document.body.style.minHeight='300vh';window.scrollTo(0,200);
  if(scrollY){
    press();move(-60);check(document.querySelectorAll('header').length===2,'En-tête de l’écran suivant');
    move(-far);lift(-far);rest();check(shown()==='dates'&&scrollY===0&&document.querySelectorAll('header').length===1,'Nouvel écran en haut');
  }
  document.body.style.minHeight='';home();

  same('Geste trop court',()=>drag(-25));
  same('Défilement vertical',()=>drag(-80,200));
  same('Geste en diagonale',()=>drag(-120,90));
  same('Geste annulé par le système',()=>{
    press();move(-150);touch('touchcancel',[],[[200,300]],main);lift(-180);rest();
  });
  same('Deux doigts',()=>{
    touch('touchstart',[[200,300],[250,300]],[[250,300]],main);move(-150);lift(-150);rest();
  });
  same('Second doigt pendant le geste',()=>{
    press();move(-150);touch('touchstart',[[50,300],[250,300]],[[250,300]],main);lift(-150);rest();
  });
  $('agenda').click();
  same('Geste dans un champ',()=>drag(-far,0,$('query')));

  // Rien n'est perdu : ces états ne se quittent qu'avec un bouton.
  openEdit();$('symptoms').value='brouillon fictif';
  same('Fiche ouverte',()=>drag(-far));check($('symptoms').value==='brouillon fictif','Brouillon conservé');
  $('therapy').click();editDose();same('Prise ouverte',()=>drag(-far));
  $('therapy').click();$('fav-name').value='fictif';same('Favori en saisie',()=>drag(-far));
  $('agenda').click();drag(far);check(shown()==='home','Un favori non enregistré ne bloque pas les autres écrans');
  $('consult').click();$('visits-tab').click();editVisit();same('Rendez-vous ouvert',()=>drag(-far));
  $('consult').click();$('pdf-tab').click();$('notes-toggle').click();same('Partage choisi',()=>drag(-far));
  window.finishExport();
  $('prefs').click();$('pass').value='phrase fictive';
  same('Phrase de passe saisie',()=>drag(far));check($('pass').value==='phrase fictive','Phrase conservée');
  clearPass();
  const files=new DataTransfer();files.items.add(new File(['fictif'],'fictif.avf'));$('restoreFile').files=files.files;
  same('Sauvegarde choisie',()=>drag(far));check($('restoreFile').files.length===1,'Fichier conservé');
  $('restoreFile').value='';$('restore-panel').hidden=false;same('Restauration en cours',()=>drag(far));cancelRestore();
  drag(far);check(shown()==='report','Geste de nouveau actif');
  check(readStored()===before,'Journal inchangé');
  home();check(!window.__errs.length,window.__errs.join(','));
  return true;
}
