// Disposable journal only. Restore the initial active entry for the widget test.
async function verifyV4(){
  if(window.JournalAndroid ? window.__avfDisposable!==true :
     typeof storageKey==='undefined'||storageKey!=='journal-avf-smoke-only')
    throw Error('Stockage de recette requis');
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const original=records, calm=calmDays;
  const yesterday=new Date();yesterday.setDate(yesterday.getDate()-1);yesterday.setHours(23,0,0,0);
  const a=create(yesterday.getTime(),true);
  const b={...create(a.start-3600000,false),end:a.start-1800000,pain:'0'};
  check(await commit([a,b],{}),'seed');
  home();
  await $('start').onclick();
  check(!$('edit').hidden&&current()&&!$('end').value,'unexpected automatic end');
  $('unknown-end').click();
  await $('entry').onsubmit({preventDefault(){}});
  check(!current()&&records.find(r=>r.id===a.id).end===null,'unknown end');
  pickDay(day(a.start));
  check($('grid').querySelector('[aria-pressed=true] small').textContent==='×2','count');
  check($('history').children.length===2&&$('calm-action').hidden,'filter');
  $('today').click();
  check(!$('history').querySelector('button'),'today filter');
  await $('calm-action').onclick();
  check($('grid').querySelector('.calm'),'calm day');
  monthStart='2024-02-01';calendar();
  check($('grid').querySelectorAll('button').length===29,'leap year');
  $('prev').click();check(monthStart==='2024-01-01','previous');
  $('next').click();check(monthStart==='2024-02-01','next');
  $('trends').click();
  for(const button of document.querySelectorAll('[data-days]')){
    button.click();
    check(+$('unknown-total').textContent===Number(button.dataset.days)-2,'coverage');
    check($('breakdown').textContent.includes('0 h 30 min (1/2')&&$('pain-average').textContent==='0/10','incomplete data');
  }
  check(document.documentElement.scrollWidth<=innerWidth,'report overflow');
  check(await commit(original,calm),'restore');home();
  check(document.documentElement.scrollWidth<=innerWidth,'home overflow');
  check(!window.__errs.length,window.__errs.join(','));
  return true;
}
