async function verifyCritical(){
  if(!window.__avfDisposable || !window.JournalAndroid)throw Error('Émulateur de recette requis');
  const check=(ok,message)=>{if(!ok)throw Error(message)};
  const original=[records,calmDays,treatments,visits], now=Date.now, ask=window.confirm;
  const submit=()=>$('entry').onsubmit(new Event('submit',{cancelable:true}));
  let clock=new Date().setHours(12,0,0,0), prompts=0;
  try{
    Date.now=()=>clock;
    window.confirm=()=>{prompts++;return false};
    for(const delay of [80,250,600]){
      check(await commit([],{}, {library:[],doses:[]},[]),'Initialisation');
      home();
      await $('start').onclick();
      clock+=delay;
      await $('start').onclick();
      check(records.length===1 && current()?.start===clock-delay && !prompts,'Double appui '+delay);
    }
    clock+=3500;
    await $('start').onclick();
    check(current() && prompts===1,'Clôture accidentelle');
    check(await commit([]),'Préparation des dates');
    openEdit();
    $('begin').value=local(clock+86400000);
    await submit();
    check(!records.length,'Début futur');
    $('begin').value=local(clock-60000);
    $('end').value=local(clock+60000);
    await submit();
    check(!records.length,'Fin future');
    $('begin').value=local(clock-9*86400000);
    $('end').value=local(clock);
    await submit();
    check(!records.length && prompts===2,'Annulation durée longue');
    window.confirm=()=>true;
    await submit();
    check(records.length===1 && records[0].end,'Confirmation durée longue');
    const start=Date.parse('2026-03-04T22:30:00Z');
    const paris={...create(start,false),startOffset:60,startDay:'2026-03-04'};
    const calm={'2026-03-05':true};
    check(await commit([paris],calm) && await commit(records),'Écriture dates');
    check(attackLocal(records[0])==='2026-03-04T23:30' && calmDays['2026-03-05'],'Jour calme perdu');
    const legacy={...paris};
    delete legacy.startOffset;
    delete legacy.startDay;
    check(parseJournal({version:2,records:[legacy],calm:{[day(start)]:true}}).calm[day(start)],'Conflit ancien');
    const pass='phrase fictive 071';
    $('pass').value=pass;
    $('pass-again').value='erreur';
    $('reveal').click();
    check($('pass').type==='text','Affichage');
    $('reveal').click();
    check($('pass-again').type==='password','Masquage');
    await $('backup').onclick();
    check($('status').textContent.includes('correspondent'),'Confirmation phrase');
    const raw='{cassé 🔐', encrypted=await protect(raw,pass,true);
    check(await unprotect(encrypted,pass)===raw,'Secours');
    let rejected=false;
    try{await unprotect(encrypted,pass+'!')}catch{rejected=true}
    check(rejected,'Mauvaise phrase');
    const big=Array.from({length:2700},(_,i)=>({...create(start+i,false),symptoms:'é'.repeat(1000)}));
    check(await commit(big,{}),'Stockage volumineux');
    const file=await protect(records,pass);
    check(file.data.length>7000000,'Volume insuffisant');
    const result=await unprotect(file,pass);
    check(JSON.stringify(result)===snapshot,'Retour gros journal');
    return true;
  }finally{
    Date.now=now;
    window.confirm=ask;
    check(await commit(...original),'Rétablissement du jeu de recette');
    home();
  }
}
