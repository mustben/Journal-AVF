// Disposable WebView only. The Android launcher seeds three fictional favorites.
async function verifyTags(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(v,m)=>{if(!v)throw Error(m)};
  const event={preventDefault(){}};
  const source=records;
  const tag=(id,area='live-tags')=>$(area).querySelector('[data-favorite=fav'+id+']');
  const input=(key,value)=>{
    const node=$('related').lastChild.querySelector('[data-key='+key+']');
    node.value=value;node.dispatchEvent(new Event('input',{bubbles:true}));
  };
  check(tag(0)&&tag(1)&&tag(2),'upgraded library');
  await tag(0).onclick();
  check(treatments.doses.length===1&&!treatments.doses[0].amount&&treatments.doses[0].link===current().id,'quick write');
  await $('undo').onclick();
  check(!treatments.doses.length,'quick undo');
  await tag(0).onclick();
  check($('live-tags').querySelector('button')===tag(1),'tags moved during a tap');
  home();
  check($('live-tags').querySelector('button')===tag(0),'frequency');
  const old=window.confirm;
  try{
    window.confirm=()=>false;
    await tag(0).onclick();
    check(treatments.doses.length===1,'accidental double tap');
    window.confirm=()=>true;
    await tag(0).onclick();
  }finally{window.confirm=old}
  check(tag(0).textContent.includes('×2'),'repeated');
  $('live-doses').firstChild.click();
  $('amount').value='2';$('unit').value='unités';
  await $('dose-form').onsubmit(event);
  check(treatments.doses.length===2&&treatments.doses.some(d=>d.amount==='2'),'edit live dose');
  $('therapy').click();
  const control=(id,label)=>[...$('library').querySelector('[data-archive=fav'+id+']').parentNode.querySelectorAll('button')].find(b=>b.textContent===label);
  await control(1,'Épingler').onclick();
  check(orderedLibrary()[0].id==='fav1','pin');
  await control(0,'Épingler').onclick();
  await control(0,'↑').onclick();
  check(orderedLibrary()[0].id==='fav0','order');
  control(0,'Modifier').click();$('fav-name').value='Bravo renommé';
  await $('library-form').onsubmit(event);
  await control(2,'Archiver').onclick();
  home();
  check(tag(0).textContent.includes('renommé')&&tag(0).textContent.includes('×2')&&!tag(2)&&treatments.doses[0].name==='Bravo','historical name');
  openEdit(current());tag(1,'entry-tags').click();
  check(draftDoses.length===3,'existing linked');
  home();check(treatments.doses.length===2,'cancel');
  $('past').click();
  const past=Date.now()-86400000;
  $('begin').value=local(past);
  tag(1,'entry-tags').click();input('at',local(past+60000));input('outcome','Partiel');input('delay','15');
  tag(0,'entry-tags').click();
  $('other-dose').click();input('name','Autre fictif');
  $('treatment').value='Texte libre fictif';
  check(document.documentElement.scrollWidth<=innerWidth,'form overflow');
  await $('entry').onsubmit(event);
  const added=records.find(r=>!r.active);
  check(added.treatment==='Texte libre fictif'&&treatments.doses.filter(d=>d.link===added.id).length===3,'new crisis');
  openEdit(added);
  check(draftDoses[0].delay==='15'&&local(draftDoses[0].at)===local(past+60000),'draft fields');
  $('related').lastChild.querySelector('button').click();
  await $('entry').onsubmit(event);
  check(treatments.doses.length===4,'edit existing without duplicates');
  const pass='recette-fictive-070',data=journalPayload(records,calmDays);
  const restored=parseJournal(await unprotect(await protect(data,pass),pass));
  check(restored.meds.doses[0].favoriteId==='fav0'&&restored.meds.library.some(f=>f.pin===1),'metadata backup');
  $('consult').click();
  const chart=$('insights').querySelectorAll('select')[1];
  chart.value='3';chart.onchange();
  check($('insights').querySelector('.dose-totals strong').textContent==='4','statistics');
  $('pdf-tab').click();check(!paper.textContent.includes('Bravo'),'PDF privacy');
  $('drug-toggle').click();check(paper.textContent.includes('Bravo'),'PDF inclusion');
  check(await commit(source,{}, {...treatments,doses:treatments.doses.filter(d=>d.link===source[0].id)}),'reset');
  check(!window.__errs.length,window.__errs.join(','));
  home();return true;
}
