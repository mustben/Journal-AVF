async function smoke(stage) {
  if (typeof storageKey === 'undefined' || storageKey !== 'journal-avf-smoke-only' || window.JournalAndroid)
    throw Error('Stockage de recette requis');
  const $ = id => document.getElementById(id);
  const assert = (ok, msg) => { if (!ok) throw Error(msg); };
  if (stage === 'start') {
    assert($('start'), 'Bouton de saisie rapide absent');
    await $('start').onclick();
    assert($('start').textContent === 'Terminer la crise', 'La crise ne démarre pas');
    return 'Démarrage';
  }
  if (stage === 'end') {
    assert($('start')?.textContent === 'Terminer la crise', 'La crise active ne survit pas au rechargement');
    await new Promise(resolve=>setTimeout(resolve,3100));
    const previous=window.confirm;
    try { window.confirm=()=>true; await $('start').onclick(); }
    finally { window.confirm=previous; }
    assert($('end').value, 'L’heure de fin n’est pas notée');
    $('pain').value = '8'; $('symptoms').value = 'Œil qui pleure';
    await $('entry').onsubmit(new Event('submit',{cancelable:true}));
    return 'Fin et fiche';
  }
  if (stage === 'report') {
    assert($('history')?.textContent.includes('8/10'), 'La fiche modifiée ne survit pas au rechargement');
    $('consult').click();
    assert($('total').textContent === '1', 'Le résumé doit compter la crise');
    $('from').value = '2000-01-01'; $('to').value = '2000-01-02'; $('to').dispatchEvent(new Event('input',{bubbles:true}));
    assert($('total').textContent === '0', 'Le filtre doit exclure la crise');
    return 'Persistance et filtre';
  }
  if (stage === 'conflict') {
    const key = storageKey;
    const existing = JSON.parse(localStorage.getItem(key));
    assert(Array.isArray(existing) && existing.length, 'Stockage de recette absent');
    const external = {...existing[0],id:'external-change',active:false};
    localStorage.setItem(key,JSON.stringify([...existing,external]));
    await $('start').onclick();
    assert(JSON.parse(localStorage.getItem(key)).some(r=>r.id==='external-change'), 'Une écriture concurrente est écrasée');
    assert($('status').textContent.includes('autre fenêtre'), 'Conflit non signalé');
    return 'Écriture externe conservée et conflit signalé';
  }
  if (stage === 'backup') {
    assert($('backup'), 'Sauvegarde chiffrée absente');
    const sample=[{id:'sample',start:1700000000000,end:null,active:false,approx:false,side:'',pain:'',symptoms:'Note-test',treatment:'',relief:''}];
    const envelope=await protect(sample,'essai-long-123');
    assert(!JSON.stringify(envelope).includes('Note-test'),'Note lisible dans la sauvegarde');
    assert(JSON.stringify(await unprotect(envelope,'essai-long-123'))===JSON.stringify(parseJournal(sample).records),'Restauration inexacte');
    let rejected=false; try { await unprotect(envelope,'mot de passe invalide'); } catch { rejected=true; }
    assert(rejected,'Mauvais mot de passe accepté');
    $('prefs').click();
    const selectBackup=()=>{
      const uploaded=new DataTransfer();
      uploaded.items.add(new File([JSON.stringify(envelope)],'test.avf',{type:'application/octet-stream'}));
      $('restoreFile').files=uploaded.files;
      $('pass').value='essai-long-123';
    };
    selectBackup();
    await $('restore').onclick();await $('apply-restore').onclick();
    assert(records.filter(r=>r.id==='sample').length===1, 'La restauration via le journal a échoué : '+$('status').textContent);
    selectBackup();
    await $('restore').onclick();await $('apply-restore').onclick();
    assert(records.filter(r=>r.id==='sample').length===1, 'La restauration duplique une fiche : '+$('status').textContent);
    return 'Sauvegarde, contrôle du mot de passe, restauration et dédoublonnage';
  }
}
