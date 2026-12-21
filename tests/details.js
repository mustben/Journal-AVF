// Doublons de prises, épingles archivées, choix de restauration et voyage. Vide le journal de recette.
async function verifyDetails(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const empty={library:[],doses:[]},ask=window.confirm,now=Date.now;
  const submit=()=>$('entry').onsubmit(new Event('submit',{cancelable:true}));
  let prompts=0,answer=false;
  try{
    window.confirm=()=>{prompts++;return answer};

    // Déplacer une prise sur une autre demande confirmation, quel que soit l'ordre.
    const start=Math.floor(Date.now()/60000)*60000-86400000,crisis={...create(start,false),end:start+1800000,endOffset:offsetAt(start)};
    const dose=(id,at)=>({id,name:'Fictif',kind:'Crise',at,amount:'',unit:'',outcome:'',delay:'',link:crisis.id});
    for(const moved of [0,1]){
      prompts=0;answer=false;
      check(await commit([crisis],{}, {library:[],doses:[dose('a',start),dose('b',start+300000)]},[]),'Deux prises');
      openEdit(records[0]);
      const field=$('related').children[moved].querySelector('[data-key=at]');
      field.value=local(start+(moved?0:300000));field.dispatchEvent(new Event('input'));
      await submit();
      check(prompts===1&&treatments.doses.some(d=>d.at===start)&&treatments.doses.some(d=>d.at===start+300000),'Confirmation du doublon '+moved);
      answer=true;await submit();
      check(prompts===2&&treatments.doses[0].at===treatments.doses[1].at,'Doublon accepté '+moved);
    }
    openEdit(records[0]);await submit();
    check(prompts===2,'Doublon déjà accepté : pas de nouvelle question');

    // Réordonner les favoris ne modifie pas l'épingle d'un favori archivé.
    const favorite=(id,pin,archived=false)=>({id,name:id,kind:'Crise',archived,...(pin?{pin}:{})});
    check(await commit([],{}, {library:[favorite('fa',1),favorite('fb',2,true),favorite('fc')],doses:[]},[]),'Favoris');
    $('therapy').click();
    const button=(id,label)=>[...$('library').querySelector('[data-archive='+id+']').parentNode.querySelectorAll('button')].find(b=>b.textContent===label);
    const pin=id=>treatments.library.find(f=>f.id===id).pin;
    await button('fc','Épingler').onclick();
    check(pin('fa')===1&&pin('fc')===2&&pin('fb')===2,'Épingle archivée conservée');
    await button('fb','Réactiver').onclick();
    await button('fc','↑').onclick();
    check(new Set(['fa','fb','fc'].map(pin)).size===3,'Positions distinctes après réactivation');

    // Le choix de la crise à garder en cours survit à un autre choix.
    const mine=create(Date.now()-60000,true),other=create(Date.now()-120000,true);
    check(await commit([{...crisis},mine],{},empty,[]),'Journal local');
    $('prefs').click();
    previewRestore(parseJournal([{...crisis,pain:'7'},other]));
    $('conflicts').querySelector('[value=file]').click();
    const pick=()=>$('restore-warning').querySelector('select');
    check($('apply-restore').disabled&&pick().value==='','Choix de la crise requis');
    pick().value=other.id;pick().onchange();
    $('conflicts').querySelector('[value=local]').click();
    check(pick().value===other.id&&!$('apply-restore').disabled,'Choix de la crise conservé');
    await $('apply-restore').onclick();
    check(records.length===3&&current().id===other.id&&records.find(r=>r.id===crisis.id).pain==='','Restauration appliquée');

    // Voyage : la clôture rapide reste possible. Un vrai passage de minuit demande une vérification.
    const midnight=new Date().setHours(0,0,0,0);
    Date.now=()=>midnight+1800000;
    const offset=offsetAt(midnight)-180;
    const abroad={...create(midnight,true),startOffset:offset,startDay:wallInput(midnight,offset).slice(0,10)};
    check(await commit([abroad],{},empty,[]),'Crise commencée ailleurs');home();
    await $('start').onclick();
    check(records[0].end===midnight+1800000&&!current(),'Clôture rapide en voyage');
    check(await commit([create(midnight-600000,true)],{}),'Crise avant minuit');home();
    await $('start').onclick();
    check(current()&&!$('edit').hidden,'Vérification après minuit');
  }finally{Date.now=now;window.confirm=ask}
  check(await commit([],{},empty,[]),'Nettoyage');
  home();
  check(!window.__errs.length,window.__errs.join(','));
  return true;
}
