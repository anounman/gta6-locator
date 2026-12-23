/* Made by tools/11_pages.py from the script at the top of index.html. Change it there. */
/* The site moved. What was ticked is stored per address, so each old address packs it into the link and passes it on: #move/<data>~<page>.
   It keeps the address of the page, so the pages from tools/11_pages.py use the same script (move.js is a copy of it).
   Anybody can write such a link, so only plain ticks, a streak, a name and the theme are taken from it, and nothing is ever unticked. */
(()=>{const NEXT={'gta6-locator.vercel.app':'https://gta6guru.vercel.app/','gta6guru.vercel.app':'https://www.vicefinder.site/'}[location.hostname],
  get=k=>{try{return JSON.parse(localStorage.getItem('lf-'+k))}catch{return null}},put=(k,v)=>{try{localStorage.setItem('lf-'+k,JSON.stringify(v))}catch{}},int=v=>Number.isInteger(v)&&v>=0&&v<1e5,
  clean=d=>{d=d&&typeof d==='object'?d:{};return{found:(Array.isArray(d.found)?d.found:[]).filter(k=>typeof k==='string'&&/^[a-z0-9][a-z0-9-]*(:[a-z0-9-]+){2,3}$/i.test(k)&&k.length<90).slice(0,2e4),streak:int(d.streak?.n)&&int(d.streak?.d)?{n:d.streak.n,d:d.streak.d}:null,name:typeof d.name==='string'?d.name.replace(/[<>&"'`]/g,'').slice(0,24):null,theme:/^(light|dark)$/.test(d.theme)?d.theme:null}},
  join=(a,b)=>({found:[...new Set([...a.found,...b.found])],streak:!a.streak||b.streak&&b.streak.d>a.streak.d?b.streak:a.streak,name:a.name||b.name,theme:a.theme||b.theme}),
  m=/^#move\/([\w-]*)~?(.*)$/.exec(location.hash);let came=null,page=location.hash.slice(1);
  if(m){page=m[2];try{came=clean(JSON.parse(decodeURIComponent(escape(atob(m[1].replace(/-/g,'+').replace(/_/g,'/'))))))}catch{}}
  if(!NEXT&&!came&&!m)return;
  const own=clean({found:get('found'),streak:get('streak'),name:get('name'),theme:get('theme')}),all=came?join(own,came):own;
  if(NEXT){const some=all.found.length||all.streak||all.name||all.theme,s=some?btoa(unescape(encodeURIComponent(JSON.stringify(all)))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=/g,''):'';
    location.replace(NEXT+location.pathname.slice(1).replace(/index\.html$/,'')+(s?'#move/'+s+'~'+page:page?'#'+page:''));return}
  if(came){const n=all.found.length-own.found.length;if(n>0){const f=get('found');put('found',[...new Set([...(Array.isArray(f)?f:[]),...all.found])]);window.moved=n}for(const k of['streak','name','theme'])if(all[k])put(k,all[k])}
  history.replaceState(null,'',location.pathname+location.search+(page?'#'+page:''))})()