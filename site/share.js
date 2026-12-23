// Pictures people can post, drawn on a canvas on the phone. Nothing is uploaded.
// open('film' | 'card' | 'lights' | 'gamecard', arg, api)
const BASE=new URL('.',import.meta.url),url=p=>new URL(p,BASE).href;
const D='"Big Shoulders","Arial Narrow",sans-serif',B='Barlow,sans-serif',W=1080;
const INK='#080b18',RASP='#d4124f',SIG='#ffd23f',SOFT='#c3c6de';
const num=n=>Number(n||0).toLocaleString('en-US'),wait=ms=>new Promise(r=>setTimeout(r,ms));
const host=()=>/^(localhost|127\.|0\.0\.0\.0|\[::1\])|^$|\.vercel\.app$/.test(location.host)?'vicefinder.site':location.host.replace(/^www\./,'');
const TRACK={N:['None','#1f9d57','#fff'],S:['Standard','#e39a08','#1a1200'],A:['Advanced','#e0243c','#fff'],V:['Varies','#8460e6','#fff'],M:['Military','#7d879c','#fff'],'?':['Not known yet','#5b6582','#fff']};

/* ---------- pictures and fonts ---------- */
const pics=new Map();let lost=0; // pictures that did not come, so the page can say so
function load(p){if(!p)return Promise.resolve(null);let q=pics.get(p);if(!q){q=new Promise(r=>{const i=new Image(),end=v=>{clearTimeout(t);if(!v&&pics.get(p)===q)pics.delete(p);r(v)},t=setTimeout(end,8000,null);i.decoding='async';i.onload=()=>end(i);i.onerror=()=>end(null);i.src=url(p)});pics.set(p,q);if(pics.size>14)pics.delete(pics.keys().next().value)}return q.then(i=>{if(!i)lost++;return i})}
const fonts=()=>Promise.race([wait(4000),Promise.all(['900 80px "Big Shoulders"','800 80px "Big Shoulders"','700 80px "Big Shoulders"','500 20px Barlow','600 20px Barlow'].map(f=>document.fonts.load(f,'Aa1'))).catch(()=>{})]);

/* ---------- drawing tools ---------- */
const board=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));const g=c.getContext('2d');g.imageSmoothingQuality='high';return[c,g]};
const grad=(g,x0,y0,x1,y1,st)=>{const q=g.createLinearGradient(x0,y0,x1,y1);st.forEach(([p,c])=>q.addColorStop(p,c));return q};
const shape=(g,p)=>{g.beginPath();p.forEach((q,i)=>g[i?'lineTo':'moveTo'](q[0],q[1]));g.closePath()};
const cut=(g,x,y,w,h,k=22)=>shape(g,[[x,y],[x+w,y],[x+w,y+h-k],[x+w-k,y+h],[x,y+h]]);
const cover=(g,im,x,y,w,h,fy=.5)=>{const r=Math.max(w/im.width,h/im.height),sw=w/r,sh=h/r;g.drawImage(im,(im.width-sw)/2,(im.height-sh)*fy,sw,sh,x,y,w,h)};
// Soft background without the canvas filter, which older Safari does not have: draw it small, then large again.
function soft(g,im,x,y,w,h,blur,fy){if(blur<1.5)return cover(g,im,x,y,w,h,fy);let k=1/blur,[a,ag]=board(w/2,h/2);cover(ag,im,0,0,a.width,a.height,fy);for(let s=.5;s>k*1.01;){const n=Math.max(k,s/2),[b,bg]=board(w*n,h*n);bg.drawImage(a,0,0,b.width,b.height);a=b;s=n}
  for(let s=a.width/w;s<.45;s*=2){const[b,bg]=board(w*s*2,h*s*2);bg.drawImage(a,0,0,b.width,b.height);a=b}g.drawImage(a,x,y,w,h)}
const wide=(g,t,f)=>{g.font=f;return g.measureText(t).width};
const fit=(g,t,w,max,wt=900,fam=D)=>Math.min(max,100*w/Math.max(1,wide(g,t,`${wt} 100px ${fam}`)));
function say(g,t,x,y,size,col,{wt=800,fam=D,max=0,al='left',up=fam===D}={}){if(up)t=String(t).toUpperCase();if(max)size=fit(g,t,max,size,wt,fam);g.font=`${wt} ${size}px ${fam}`;g.fillStyle=col;g.textAlign=al;g.fillText(t,x,y);const w=g.measureText(t).width;g.textAlign='left';return w}
function spaced(g,t,x,y,size,gap,max){g.font=`800 ${size}px ${D}`;const total=k=>[...t].reduce((a,c)=>a+g.measureText(c).width+k,0);let w=total(gap);if(w>max){size*=max/w;gap*=max/w;g.font=`800 ${size}px ${D}`}for(const c of t){g.fillText(c,x,y);x+=g.measureText(c).width+gap}}
function grain(g,w,h){const[n,c]=board(160,160),d=c.createImageData(160,160);for(let i=0;i<d.data.length;i+=4){d.data[i]=d.data[i+1]=d.data[i+2]=Math.random()*255;d.data[i+3]=15}c.putImageData(d,0,0);g.fillStyle=g.createPattern(n,'repeat');g.fillRect(0,0,w,h)}
// A block of huge type. Finds the line breaks that fill the box best. Every line is as wide as the block.
function plan(g,words,w,h,max,ratio=2.3,breaks){const wt=900,CAP=.8,GAP=.07;let best=null;const test=(lines,pen=1)=>{let s=lines.map(l=>fit(g,l,w,max,wt));const lo=Math.min(...s);s=s.map(v=>Math.min(v,lo*ratio));const tot=s.reduce((a,v)=>a+v*(CAP+GAP),0)-s[s.length-1]*GAP,k=Math.min(1,h/tot);s=s.map(v=>v*k);const ink=lines.reduce((a,l,i)=>a+s[i]*wide(g,l,`900 ${s[i]}px ${D}`),0),low=Math.min(...s),sc=ink*(low<70?.6:low<100?.85:1)*pen;if(!best||sc>best.sc)best={lines,s,sc,h:tot*k,last:s[s.length-1]*CAP}};
  {const n=words.length;for(let m=0;m<1<<(n-1);m++){const L=[[words[0]]];for(let i=1;i<n;i++)m>>(i-1)&1?L.push([words[i]]):L[L.length-1].push(words[i]);if(L.length>4)continue;let at=0,odd=0;if(breaks)for(const l of L.slice(0,-1)){at+=l.length;if(!breaks.includes(at))odd++}test(L.map(l=>l.join(' ')),.74**odd*(L.slice(0,-1).some(l=>/^(&|AND|THE|A|OF|TO|DE)$/.test(l[l.length-1]))&&!breaks?.8:1))}}
  best.draw=(x,y,col='#fff')=>{g.fillStyle=col;best.lines.forEach((l,i)=>{const s=best.s[i];y+=s*CAP;g.font=`900 ${s}px ${D}`;g.fillText(l,x-s*.02,y);y+=s*GAP});return y};return best}
const name=(g,t,w,h,max)=>plan(g,t.toUpperCase().split(' ').filter(Boolean),w,h,max);
function logo(g,x,y,s){g.fillStyle=RASP;g.fillRect(x,y,s,s);g.save();g.translate(x+s*.14,y+s*.14);g.scale(s*.03,s*.03);g.lineWidth=2.6;g.lineJoin='miter';g.strokeStyle='#fff';g.stroke(new Path2D('M5 2.5H16L19 5.5V13L12 21.5L5 13ZM9 10H15M12 7V13'));g.restore()}
function foot(g,y,t='Unofficial fan map for GTA 6',right){logo(g,60,y,60);const mw=right?600:880;say(g,host(),138,y+30,40,'#fff',{max:mw});say(g,t,138,y+60,27,SOFT,{wt:500,fam:B,max:mw});if(right)say(g,right,W-60,y+46,44,SIG,{al:'right',max:280})}
const LIGHT={dusk:[[0,'#1b1f5e'],[.3,'#7a2a78'],[.55,'#e0406a'],[.78,'#ff9a55'],[1,'#c45a5a']],night:[[0,'#0c1540'],[.45,'#24367c'],[.75,'#4a5da6'],[1,'#2a3566']],day:[[0,'#7fa6e6'],[.5,'#f3e4de'],[.8,'#ffdcae'],[1,'#e8bd9e']]};
/* place photo, coloured light, dark floor, then type, then the car on top */
function stage(g,H,bd,hz,time,blur){if(bd){soft(g,bd,-10,-10,W+20,hz+190,blur,.4)}else{g.fillStyle='#e8d9e4';g.fillRect(0,0,W,hz+190)}
  g.globalCompositeOperation='multiply';g.fillStyle=grad(g,0,0,0,hz+190,LIGHT[time]||LIGHT.dusk);g.fillRect(0,0,W,hz+190);g.globalCompositeOperation='source-over';
  if(time==='dusk'){g.globalCompositeOperation='screen';g.globalAlpha=.34;g.fillStyle=grad(g,0,hz*.35,0,hz+60,[[0,'#ff2f7a00'],[.55,'#ff5a6a'],[.85,'#ff9a4a'],[1,'#ff9a4a00']]);g.fillRect(0,0,W,hz+60);g.globalAlpha=1;g.globalCompositeOperation='source-over'}
  if(time!=='dusk'){g.globalCompositeOperation='screen';g.fillStyle=grad(g,0,0,0,hz,time==='night'?[[0,'#101c58'],[.7,'#2b4a9c'],[1,'#d08a4a80']]:[[0,'#1c3a7a'],[.6,'#5a3a3a'],[1,'#8a4a2a']]);g.fillRect(0,0,W,hz+190);g.globalCompositeOperation='source-over'}
  g.fillStyle=grad(g,0,0,0,hz*.42,[[0,time==='day'?'#0a1c4a90':'#070a1cb8'],[1,'#070a1c00']]);g.fillRect(0,0,W,hz*.42);
  g.fillStyle=grad(g,0,hz*.74,0,hz+200,[[0,'#080b1800'],[.5,'#0b0c20d9'],[1,INK]]);g.fillRect(0,hz*.74,W,H)}
function vehicle(g,im,b,mw,mh,{air,sea,cx=W/2,mirror=1e3}={}){const r=Math.min(mw/im.width,mh/im.height),w=im.width*r,h=im.height*r,x=cx-w/2;if(air)b-=Math.min(70,mh*.14);
  if(!air){if(!sea){const s=g.createRadialGradient(0,0,0,0,0,1);s.addColorStop(0,'#02030aee');s.addColorStop(1,'#02030a00');g.save();g.translate(cx,b-16);g.scale(w*.56,44);g.fillStyle=s;g.fillRect(-1,-1,2,2);g.restore()}
    const m=Math.min(h*.45,mirror),[t,c]=board(w,m);c.save();c.translate(0,h);c.scale(1,-1);c.drawImage(im,0,0,w,h);c.restore();c.globalCompositeOperation='destination-in';c.fillStyle=grad(c,0,0,0,m,[[0,'#000'],[1,'#0000']]);c.fillRect(0,0,w,h);g.globalAlpha=.24;g.drawImage(t,x,b-12);g.globalAlpha=1}
  g.save();g.shadowColor='#04050fbb';g.shadowBlur=30;g.shadowOffsetY=12;g.drawImage(im,x,b-h,w,h);g.restore();return{x,y:b-h,w,h}}
const shadowed=(g,fn)=>{g.save();g.shadowColor='#12062e99';g.shadowBlur=34;const r=fn();g.restore();return r};
// night map around a spot. Six tiles cover the whole island at this level, only the needed ones are loaded.
async function mapPatch(g,x,y,w,h,mx,my,s){const m=8192,X=u=>x+w/2+(u-mx)*s,Y=v=>y+h/2-(v-my)*s;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle='#081024';g.fillRect(x,y,w,h);const job=[];
  for(let i=0;i<2;i++)for(let j=0;j<3;j++){const l=X(-12288+i*m),t=Y(12288-j*m);if(l<x+w&&l+m*s>x&&t<y+h&&t+m*s>y)job.push(load(`n/2_${i}_${j}.webp`).then(im=>im&&g.drawImage(im,0,0,im.width,im.height,l,t,m*s+.6,im.height/im.width*m*s+.6)))}
  await Promise.all(job);g.restore()}
function pin(g,x,y,k){g.save();g.translate(x,y);g.scale(k,k);shape(g,[[-17,-44],[9,-44],[17,-36],[17,-12],[0,0],[-17,-12]]);g.shadowColor='#000a';g.shadowBlur=26;g.fillStyle=RASP;g.fill();g.shadowColor='#0000';g.lineWidth=2.4;g.strokeStyle='#fff';g.stroke();g.beginPath();g.moveTo(-8,-28);g.lineTo(8,-28);g.moveTo(0,-36);g.lineTo(0,-20);g.lineWidth=3;g.stroke();g.restore()}

/* ---------- where things are, in words ---------- */
let api;
const hash=s=>{let h=7;for(const c of String(s))h=(h*31+c.charCodeAt(0))>>>0;return h};
const near=(l,x,y)=>l.reduce((b,t)=>{const d=Math.hypot(t.x-x,t.y-y);return d<b[1]?[t,d]:b},[null,1e9]);
const towns=min=>api.towns.filter(t=>!/County|Raceway|Airport|Retreat|Links|District/.test(t[0])&&(t[3]||0)>=min).map(t=>({n:t[0],x:t[1],y:t[2]}));
function findIt(x,y,a=''){if(x==null)return null;a=a.split(',')[0];if(a&&!/County|^Off |\?/.test(a))return['Find it in',a];const[t,d]=near(towns(0),x,y);return t&&[d<1300?'Find it in':'Find it near',t.n]}
const GROUND=["Hank's Waffles",'Lucky Plucker','Mart Nouveau','Vercetti Estate',"Lou's Restaurant",'Down the Hatch',"Captain O'Malley Marina","William's Sportswear",'Key Lento Kahuna',"Redshaw's Gas & General Store",'Wiener Club',"Frank's Waffles",'Genesis Motel','Fontana Motorsports','Tisha-Wocka Flea Market','Casas del Sol','City Hall','Bao Hound','Wonder Whale Statue','Pearl Hotel & Restaurant','Tallaloko Lakeside Resort',"Merlin's Palace Casino","Tucker's Farmshop"],
  WATER=['Shoreline Market','Bocamar Bridge','Dock Ring','Bitehouse','Bobcat Key Experimental Home','La Costa','Train Bridge','Emerald Bridge'],
  SKY=['Coral Wharf Hotel & Marina','Bocamar Bridge','The Sumerian','Hamlet Water Tower','Dock Ring','The Monument of Leonidan Supremacy','Pelican Valley Observation Tower','Heathcliff Heights'];
const air=c=>/Plane|Heli/.test(c?.cn||''),sea=c=>/Boat/.test(c?.cn||'');
const spots=c=>{const n=air(c)?SKY:sea(c)?WATER:GROUND,l=n.map(q=>api.marks.find(m=>m.n===q)).filter(Boolean);return l.length?l:api.marks};
const backdrop=(c,x,y)=>x==null?spots(c)[hash(c?.slug)%spots(c).length]:near(spots(c),x,y)[0];
const ONE={'Coupes & compacts':'Coupe or compact','Trucks & buses':'Truck or bus','Police & military':'Police or military','Bicycles & scooters':'Bicycle or scooter',Luxury:'Luxury car',Electric:'Electric car','Off-road':'Off-roader'},one=c=>ONE[c]||String(c||'Vehicle').replace(/s$/,'');

/* ---------- 1. film poster ---------- */
const TITLES=[(c,t)=>['Last exit','to '+t],(c,t)=>['The',c,'job'],()=>['Leonida man','strikes','again'],()=>['The gator','ate the','evidence'],()=>['Fast and','uninsured'],(c,t)=>['Nobody','leaves',t],()=>['Swamp now,','pay later'],()=>['The pelican','saw','everything'],()=>['Bail money','blues'],(c,t)=>['Ten to life','in '+t],()=>['My cousin','knows','a guy'],()=>['The iguana','was','innocent'],(c,t)=>['Goodbye,',t],()=>['High tide,','low morals'],()=>['Sunburn and','handcuffs'],()=>['Meet me','behind the','bait shop'],(c)=>[c,'by night'],()=>['Officer, it','was like','that'],()=>['Two keys','and a','flamingo'],(c,t)=>['Five stars','over',t],()=>['Technically','it was','parked'],()=>['Hurricane','party of one'],(c,t)=>['The','getaway','brunch'],(c)=>['Sorry about','your',c]];
const TAGS=[()=>'The tracker was on the whole time.',p=>`Nobody meets at ${p} for the food.`,()=>'Trust no one in flip-flops.',()=>'Based on a true insurance claim.',()=>'Crew of five. Seats for two.',()=>'One car. No plan. Low tide.',p=>`It all went wrong at ${p}.`,()=>'Crime pays. Parking does not.',()=>'The gator was not in the plan.',()=>'This time the lease is personal.',()=>'In a world without turn signals.',()=>'The loot was hot. So were the seats.',()=>'Everybody runs. Nobody stretches.',()=>'The getaway was perfect. The gas tank was not.',()=>'No air conditioning. No witnesses.',()=>'She said ten minutes. It was dawn.',p=>`One table at ${p}. No way out.`,()=>'Every plan is good until the bridge goes up.',()=>'He came for the money. He stayed for the key lime pie.',()=>'Some cars find you. Usually at a red light.',p=>`The coffee at ${p} is cold. So is the case.`,()=>'Nine flamingos. One alibi.'];
const RATED=['Sunburn, shouting and one alligator','Loud shirts and poor decisions','Reckless parking and mild swamp','Strong language from a parrot','Flip-flops at high speed'];
const THE=/^(Church|Lighthouse|Train Bridge|Christmas House|Containers|Blanco Memorial|Dock Ring|Bobcat Key|Wiener Club|City Hall$|Hamlet Water|Bocamar|Emerald Bridge|Pelican Valley|Wonder Whale|Hoffman|Tisha|Swampy Sal's Sign|Emerald Springs Sign|Imperial|Stone Hills|St\. Lucia|Wild Hog|Hollow Earth|Vercetti|Genesis Motel|Pearl Hotel|Sahara)/,thePlace=n=>/^The /.test(n)?'the '+n.slice(4):n!=='City Hall'&&THE.test(n)?'the '+n:n;
function shortName(n){const w=n.split(' ');if(w.length<2)return n;let t=w.pop();while(w.length&&(t.length<4||/^[\w-]*\d[\w-]*$/.test(t)||t==='Retro'||t==='Custom'))t=w.pop()+' '+t;return t}
async function drawFilm(g,H,o){const S=H>1700,P=!S&&H<1500,T=S?150:0,Y=S?{st:262,t:300,th:560,hz:1170,b:1360,tag:1484}:P?{st:104,t:140,th:430,hz:830,b:968,tag:1068}:{st:112,t:152,th:580,hz:1000,b:1190,tag:1306};
  const c=o.car,[bd,im]=await Promise.all([load('p/'+o.place.f),c.cut?load('car/'+c.cut[0]+'.webp'):null,fonts()]);
  g.fillStyle=INK;g.fillRect(0,0,W,H);stage(g,H,bd,im?Y.hz:Y.b-60,o.time,im?4:1);
  g.fillStyle='#fff';spaced(g,(o.star||'You').toUpperCase(),60,Y.st,60,11,960);
  const ls=TITLES[o.t%TITLES.length](shortName(c.n),o.town),br=ls.map((l,i)=>ls.slice(0,i+1).join(' ').split(' ').length),t=plan(g,ls.join(' ').toUpperCase().split(' '),W-112,im?Y.th:Y.b-Y.t,im?430:560,2.6,br);shadowed(g,()=>t.draw(60,im?Y.t:Y.b-t.h));
  if(im)vehicle(g,im,Y.b,1010,Math.min(im.height/im.width>.7?690:570,Y.b-Y.t-t.h+t.last*.34),{air:air(c),sea:sea(c),mirror:P?60:86});
  say(g,TAGS[o.g%TAGS.length](thePlace(o.place.n)),60,Y.tag,54,SIG,{wt:700,max:W-120,up:false});
  const spd=c.spd!=null?c.spd.toFixed(1):'too fast',bill=[[['with the',c.n]],[['speed',spd],['tracker',{N:'none',S:'standard',A:'advanced',M:'military',V:'it depends'}[c.tr]||'who knows']],[['filmed at',o.place.n],['in',o.town]]];if(P)bill.splice(1,1);
  let y=Y.tag+54;for(const l of bill){const wid=k=>l.reduce((a,[p,q])=>a+wide(g,p,`500 ${26*k}px ${B}`)+9+wide(g,q.toUpperCase(),`800 ${35*k}px ${D}`)+24,-24),k=Math.min(1,(W-120)/wid(1));let x=60;for(const[p,q]of l){x+=say(g,p,x,y,26*k,SOFT,{wt:500,fam:B})+9;x+=say(g,q,x,y,35*k,'#fff')+24}y+=45}
  const fy=S?H-230:H-(P?92:112);foot(g,fy,'Unofficial fan map. Not a real film.');
  // the made-up age rating
  const rw=258,rx=W-60-rw,r=RATED[(o.t+o.g)%RATED.length].split(' ');g.strokeStyle='#ffffffb0';g.lineWidth=3;g.strokeRect(rx,fy-6,rw,72);g.fillStyle='#ffffffb0';g.fillRect(rx,fy-6,60,72);say(g,'S',rx+30,fy+52,62,INK,{wt:900,al:'center'});const k=r.map((_,i)=>i).slice(1).sort((p,q)=>Math.abs(r.slice(0,p).join(' ').length-r.slice(p).join(' ').length)-Math.abs(r.slice(0,q).join(' ').length-r.slice(q).join(' ').length))[0],a=r.slice(0,k).join(' '),b=r.slice(k).join(' ');say(g,a,rx+72,fy+23,22,'#fff',{wt:600,fam:B,max:rw-82});say(g,b,rx+72,fy+51,22,'#fff',{wt:600,fam:B,max:rw-82});grain(g,W,H)}

/* ---------- names that do not give the place away ---------- */
const COLOUR=/^((deep|light|dark|navy|dusty|hot) )?(standard|gold|silver|bronze|pink|purple|red|blue|white|black|green|teal|maroon|orange|yellow|grey|gray)$|^\d+\/\d+$/i,VAGUE=/^(landmarks|curiosities|sculptures|buildings|marina|airport)$/i,
  SECRET={'Portal to 2002 Vice City':'Portal to 2002 Vice City','Marbelle Hotel':'The abandoned hotel','Ocean View Hotel':'The rooftop','Vercetti Estate':'The old mansion','Hyde Island manhunt':'The manhunt','Capri pentagram':'The pentagram'};
// The last part after a dash, and anything in brackets, is nearly always the place. Every other part with a town in it goes too.
function clean(n){n=String(n||'').trim();const town=new RegExp('\\b('+[...api.towns.map(t=>t[0]),'Lummox','Vice-Dale','Gellhorn'].map(t=>t.replace(/[^\w ]/g,'\\$&')).join('|')+')\\b','i'),end=/^(.*\S)\s+-\s+(.*)$/.exec(n);if(end&&COLOUR.test(end[2])&&!town.test(end[1]))return n;
  let l=n.replace(/\s+(in|at|near|on) [^:]*$/,(m)=>town.test(m)?'':m).replace(/\s*\([^)]*\)/g,'').replace(/\s+-\s+[^:]*$/,'').replace(/^(Racing Challenge): .*/,'$1').split(/:\s+|\s+-\s+/).filter(q=>q&&!town.test(q));
  l=l.filter((q,i)=>!l.some((p,k)=>k>i&&p.toLowerCase().startsWith(q.toLowerCase().replace(/s$/,''))));const t=l.join(': ');return/[a-z\d]{3}/i.test(t)&&!VAGUE.test(t)?t:''}

/* ---------- 2. one picture for a vehicle, place, card or secret ---------- */
function strip(g,y,h,small,big,more){g.fillStyle=SIG;shape(g,[[0,y],[W-60,y],[W-60-h*.28,y+h],[0,y+h]]);g.fill();const base=y+h*.5+h*.24,ink='#1a1400';if(!small)return say(g,big,60,base+h*.03,h*.68,ink,{wt:900,max:W-190});const s=h*.38,a=say(g,small,60,base-h*.02,s,ink,{wt:600,fam:B});const mw=more?wide(g,more,`600 ${s*.82}px ${B}`)+30:0,b=say(g,big,60+a+18,base+h*.03,h*.7,ink,{wt:900,max:W-60-a-18-90-mw});if(more)say(g,more,60+a+18+b+22,base-h*.02,s*.82,ink,{wt:600,fam:B})}
function facts(g,y,h,c){const L=[];if(c.spd!=null)L.push(['Speed out of 10',c.spd.toFixed(1),1.35]);L.push(['Tracker',...TRACK[c.tr]||TRACK['?']]);if(c.reg)L.push(['To register','$'+num(c.reg)]);if(L.length<3&&c.han!=null)L.push(['Handling',c.han.toFixed(1)]);if(L.length<3&&c.spots>1)L.push(['Places to look',num(c.spots)]);
  const n=L.length,w=(W-120-(n-1)*24)/n;L.forEach((q,i)=>{const x=60+i*(w+24),tr=q[0]==='Tracker';g.fillStyle=tr?q[2]:'#ffffff40';g.fillRect(x,y,w,6);say(g,q[0],x,y+46,29,SOFT,{wt:500,fam:B,max:w});if(tr){const ph=h-66;g.fillStyle=q[2];cut(g,x,y+64,w,ph,18);g.fill();say(g,q[1],x+18,y+64+ph*.5+Math.min(72,ph*.62)*.36,Math.min(72,ph*.62),q[3],{wt:900,max:w-42})}else say(g,q[1],x,y+h,i===0&&q[2]?(h-56)*1.24:Math.min(100,(h-56)*1.1),'#fff',{wt:900,max:w})})}
const mark=p=>p.mark!=null||/build|landmark|^place|station|terminal|airport|marina|golf/i.test(p.kind||'')&&!/gas/i.test(p.kind)||api.marks.some(m=>m.f===p.f&&m.n===p.n);
async function drawCard(g,H,o){const S=H>1700,T=S?170:0,F=S?H-250:H-92,c=o.car,p=o.place,s=o.secret,q=c||p||s,x=c?c.x:p?.x??s?.x,y=c?c.y:p?.y??s?.y,where=!o.hide&&findIt(x,y,(c||p)?.a);
  const stripH=112,sy=F-stripH-34,info=c&&(c.tr!=='?'||c.spd!=null),fh=info?172:0,fy=sy-fh-(info?32:0);const hide1=s?'I know how. Do you?':'I found it. Can you?',kind=p&&/^(.*\S)\s+-\s+(.*)$/.exec(o.name),tint=kind&&COLOUR.test(kind[2]),nm=(tint?kind[1]:o.name).replace(/\s+-\s+/g,' ');
  g.fillStyle=INK;g.fillRect(0,0,W,H);
  const bar=()=>where?strip(g,sy,stripH,where[0],where[1],c&&c.spots>1&&`and ${num(c.spots-1)} more ${c.spots===2?'spot':'spots'}`):strip(g,sy,stripH,'',hide1);
  const kick=(c?one(c.cn):s?'Secret':mark(p)?'Place':(p.kind||'Place')+(tint?', '+kind[2].toLowerCase().replace('/',' of ')+',':''))+' in GTA 6';
  // without the car's own picture (none, or it did not load) the photo, the map or big type takes over
  const[bd,car]=c?.cut?await Promise.all([load('p/'+backdrop(c,o.hide?null:x,y).f),load('car/'+c.cut[0]+'.webp'),fonts()]):[];
  if(car){const im=car,b=fy-34,hz=b-60;stage(g,H,bd,hz,'dusk',4);
    say(g,kick,60,T+86,40,'#fff',{wt:600,fam:B});const nt=T+116,tall=im.width/im.height<1.35,bh=(b-nt)*(tall?.5:.62),t=name(g,c.n,W-112,bh,430);shadowed(g,()=>t.draw(60,nt));
    vehicle(g,im,b,1010,tall?(b-nt)*.74:b-nt-t.h+t.last*.3,{air:air(c),sea:sea(c),mirror:30});info&&facts(g,fy,fh,c);bar()}
  else{const f=c?c.photo:q.f,im=await load(f&&'p/'+f);await fonts();const low=c?fy:sy,ph=low-(c?30:20);
    if(im){const big=.5;const small=im.width<700&&!(s&&o.hide);soft(g,im,0,0,W,ph,s&&o.hide?9:small?26:1,big);
      if(small){g.fillStyle='#0b0f2a70';g.fillRect(0,0,W,ph);const y0=S?T-10:0,h=640;g.save();shape(g,[[0,y0],[W,y0],[W,y0+h-70],[0,y0+h]]);g.clip();cover(g,im,0,y0,W,h);g.restore()}g.globalCompositeOperation=s?'screen':'soft-light';g.globalAlpha=s?.62:.6;g.fillStyle=grad(g,0,0,0,ph,s?[[0,'#1c2a8a'],[.45,'#8a2a86'],[.8,'#e2466a'],[1,'#ff8a4a']]:[[0,'#8a7cff'],[.4,'#ff92bc'],[.8,'#ffc27a'],[1,'#ffa860']]);g.fillRect(0,0,W,ph);g.globalAlpha=1;g.globalCompositeOperation='source-over';
      g.fillStyle=grad(g,0,0,0,ph*.3,[[0,'#070a1cb0'],[1,'#070a1c00']]);g.fillRect(0,0,W,ph*.3)}
    else if(where){await mapPatch(g,0,0,W,ph,x,y+(H>1700?500:330),.34);pin(g,W/2,ph/2-(H>1700?170:112),2.6)}
    else{const h=hash(q.n)%360;g.fillStyle=grad(g,0,0,W,ph,[[0,`hsl(${h} 70% 42%)`],[1,`hsl(${h+34} 66% 20%)`]]);g.fillRect(0,0,W,ph);g.fillStyle='#ffffff12';for(let i=-2;i<9;i++){shape(g,[[i*190+120,0],[i*190+205,0],[i*190+205-ph*.3,ph],[i*190+120-ph*.3,ph]]);g.fill()}}
    const plain=!im&&!where,steps=s?.n_steps||0,sh=steps?92:0,box=plain?low-T-200-sh:Math.min(S?520:360,(low-T)*.42),t=name(g,nm,W-112,box,plain?430:300),ty=low-(c?34:40)-sh-t.h;
    g.fillStyle=grad(g,0,ty-260,0,low,[[0,'#080b1800'],[.45,'#080b18a6'],[1,INK]]);g.fillRect(0,ty-260,W,H);
    say(g,kick,60,plain?T+86:ty-26,40,plain?'#fff':SIG,{wt:600,fam:B,max:W-120});shadowed(g,()=>t.draw(60,ty));
    // steps stay sealed: only how many there are
    if(steps){const by=low-34-62,lab=`${steps} ${steps===1?'step':'steps'}, sealed`,lw=say(g,lab,60,by+45,40,'#fff',{wt:600,fam:B})+28,n=Math.min(steps,14),bw=(W-120-lw)/Math.max(1,n);for(let i=0;i<n;i++){const a=60+lw+i*bw;g.fillStyle='#ffffffd9';shape(g,[[a+16,by],[a+bw+6,by],[a+bw-10,by+60],[a,by+60]]);g.fill()}}
    if(c)info&&facts(g,fy,fh,c);bar()}
  foot(g,F);grain(g,W,H)}

/* ---------- 3. my Leonida in lights ---------- */
// Light is added up as numbers first and turned into colour at the end, so 3 finds glow and 4,000 do not burn out.
function lamps(w,h,pts){const n=pts.length,buf=new Float32Array(w*h),q=Math.min(1,Math.log10(Math.max(1,n))/3.6),core=5.6-3.7*q,halo=Math.round(92-68*q),amp=1.25-.55*q,hal=.62-.44*q,arm=n<60?1-n/80:0,expo=n>300?Math.max(.55,.95-.36*Math.log10(n/300)):.95,R=halo,K=2*R+1,ker=new Float32Array(K*K);
  for(let j=-R;j<=R;j++)for(let i=-R;i<=R;i++){const a=Math.abs(i),b=Math.abs(j),d=(a**1.35+b**1.35)**(1/1.35),f=Math.max(0,1-d/R);let v=hal*f*f*f+amp*2.6*Math.exp(-((Math.max(a,b)/core)**4));if(arm){const l=Math.max(0,1-Math.max(a,b)/R);v+=arm*.9*l*l*Math.exp(-((Math.min(a,b)/1.7)**2))}ker[(j+R)*K+i+R]=v}
  for(const[px,py]of pts){const x=Math.round(px),y=Math.round(py),i0=Math.max(-R,-x),i1=Math.min(R,w-1-x),j0=Math.max(-R,-y),j1=Math.min(R,h-1-y);for(let j=j0;j<=j1;j++){let b=(y+j)*w+x+i0,k=(j+R)*K+R+i0;for(let i=i0;i<=i1;i++)buf[b++]+=ker[k++]}}
  const[c,g]=board(w,h),im=g.createImageData(w,h),d=im.data,ramp=[[0,120,20,70],[.22,236,52,86],[.48,255,138,60],[.74,255,214,110],[1,255,252,232]],lut=new Uint8Array(1024);for(let i=0;i<256;i++){const v=i/255;let k=0;while(k<3&&v>ramp[k+1][0])k++;const a=ramp[k],b=ramp[k+1],t=(v-a[0])/(b[0]-a[0]);for(let z=0;z<3;z++)lut[i*4+z]=a[z+1]+(b[z+1]-a[z+1])*t;lut[i*4+3]=Math.min(255,v*1.9*255)}
  for(let i=0,l=buf.length;i<l;i++){const v=buf[i];if(!v)continue;const k=(255*(1-Math.exp(-v*expo))|0)*4,o=i*4;d[o]=lut[k];d[o+1]=lut[k+1];d[o+2]=lut[k+2];d[o+3]=lut[k+3]}g.putImageData(im,0,0);return c}
async function drawLights(g,H,o){const S=H>1700,L=api.lights()||[],pr=api.prog()||{got:0,all:0,full:0,sets:[]},[tile]=await Promise.all([load('n/1_0_0.webp'),fonts()]);
  const F=S?H-230:H-92,bh=S?84:70,by=F-34-bh,top=S?196:34,end=S?1290:by-96,s=(end-top)/17150,x0=S?(W-11972*s)/2+30:W-34-11972*s,X=x=>x0+(x+9622)*s,Y=y=>top+(9590-y)*s,sea='#060a1b';
  g.fillStyle=sea;g.fillRect(0,0,W,H);
  if(tile){g.drawImage(tile,X(-12288),Y(12288),16384*s,21504*s);g.globalCompositeOperation='screen';g.globalAlpha=.5;g.drawImage(tile,X(-12288),Y(12288),16384*s,21504*s);g.globalAlpha=1;g.globalCompositeOperation='multiply';g.fillStyle=L.length>1200?'#8aa2dc':'#a3b8f0';g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'}
  const fade=(x,y,x1,y1,r)=>{g.fillStyle=grad(g,x,y,x1,y1,[[0,sea],[1,sea+'00']]);g.fillRect(...r)};fade(X(-9900),0,X(-11400)+W*.3,0,[X(-12288)-2,0,W*.4,H]);g.fillStyle=sea;g.fillRect(0,0,Math.max(0,X(-12288)),H);fade(0,Y(9700),0,Y(8000),[0,0,W,Y(8000)]);fade(0,Y(-8900)+30,0,Y(-7600),[0,Y(-7600),W,H]);fade(X(4096)+2,0,X(2600),0,[X(2600),0,W,H]);
  if(L.length){const c=lamps(W,by-60,L.map(p=>[X(p[0]),Y(p[1])]));g.globalCompositeOperation='screen';g.drawImage(c,0,0);g.globalCompositeOperation='source-over'}
  const n=num(L.length),what=L.length===1?'place found':'places found';shadowed(g,()=>{const t=S?250:60;say(g,'My Leonida',60,t+50,66,'#fff',{wt:800});say(g,'in lights',60,t+112,66,SIG,{wt:800});
    if(S){const a=say(g,n,54,1442,226,'#fff',{wt:900,max:640});say(g,what,54+a+30,1392,64,'#fff',{wt:800,max:W-120-a-24});say(g,'in GTA 6',54+a+30,1442,40,SOFT,{wt:500,fam:B})}
    else{say(g,n,54,by-(n.length>4?174:150),n.length<3?300:n.length<4?250:200,'#fff',{wt:900});say(g,what+' in GTA 6',60,by-98,38,'#fff',{wt:600,fam:B})}});
  const st=pr.sets||[],bw=(W-120+8)/Math.max(1,st.length);say(g,`${num(pr.got)} of ${num(pr.all)} cards`,60,by-20,44,'#fff',{wt:800});say(g,pr.full?`${pr.full} of ${st.length} sets full`:`${st.length} sets to fill`,W-60,by-20,44,pr.full?SIG:SOFT,{al:'right'});
  st.forEach((q,i)=>{const f=q.b?q.a/q.b:0,x=60+i*bw;g.fillStyle='#262e5e';g.fillRect(x,by,bw-8,bh);g.fillStyle=f>=1?SIG:RASP;const h=f?Math.max(7,bh*f):0;g.fillRect(x,by+bh-h,bw-8,h)});
  foot(g,F);grain(g,W,H)}

/* ---------- 4. result of the daily game ---------- */
async function drawGame(g,H,o){await fonts();const S=H>1700,T=S?190:0,F=S?H-250:H-92,g0=S?1010:742;let r=hash('d'+o.day);const rnd=()=>(r=(r*1664525+1013904223)>>>0)/4294967296;
  g.fillStyle=INK;g.fillRect(0,0,W,H);g.fillStyle=grad(g,0,0,0,g0,[[0,'#10154a'],[.34,'#5a2378'],[.6,'#d93a72'],[.84,'#ff8a4a'],[1,'#ffc46a']]);g.fillRect(0,0,W,g0);
  for(const[y,h,a]of[[.5,5,.5],[.56,8,.55],[.63,12,.6],[.71,17,.6],[.8,24,.6]]){g.fillStyle=`rgba(255,226,140,${a*.42})`;g.fillRect(0,g0*y,W,h)}
  for(const[col,lo,hi,w0]of[['#8a2a6c',.2,.46,70],['#4a1a56',.1,.3,54]])for(let x=-20;x<W;){const w=w0+rnd()*70,h=g0*(lo+rnd()*(hi-lo))*.8;g.fillStyle=col;g.fillRect(x,g0-h,w+1,h);if(rnd()>.6)g.fillRect(x+w*.45,g0-h-46,7,46);x+=w}
  const P=o.pts||[],n=P.length||1,gap=20,w=(W-120-gap*(n-1))/n,top=T+130,full=g0-top;
  P.forEach((p,i)=>{const f=Math.max(0,Math.min(1,p/1000)),h=Math.max(34,full*(.08+.92*f)),x=60+i*(w+gap),y=g0-h,hot=f>.9,col=hot?SIG:f>.5?'#ffffff':'#c9c3de';g.save();g.shadowColor='#1a0a3399';g.shadowBlur=30;g.fillStyle=col;shape(g,[[x,y],[x+w-30,y],[x+w,y+30],[x+w,g0],[x,g0]]);g.fill();g.restore();
    const inside=h>170,cols=4,cw=(w-32-(cols-1)*12)/cols;if(inside){g.fillStyle=hot?'#1a140026':'#12142a1f';for(let v=y+116;v+30<g0-14;v+=46)for(let k=0;k<cols;k++)if(rnd()>.12)g.fillRect(x+16+k*(cw+12),v,cw,26)}
    const t=num(p);if(inside)say(g,t,x+16,y+84,74,'#12142a',{wt:900,max:w-50});else{g.save();g.shadowColor='#1a0a33';g.shadowBlur=14;say(g,t,x+4,y-16,74,'#fff',{wt:900,max:w-10});g.restore()}});
  g.fillStyle=INK;g.fillRect(0,g0,W,H-g0);const y0=g0+(S?150:118);say(g,'Where in Leonida?',60,y0,S?140:118,'#fff',{wt:900,max:W-120});
  const tot=num(o.total),ty=y0+(S?300:252),a=say(g,tot,50,ty,S?330:280,SIG,{wt:900,max:620}),tx=50+a+36;say(g,o.rank||'',tx,ty-(S?120:100),76,'#fff',{wt:800,max:W-60-tx});say(g,`out of ${num((P.length||5)*1000)}`,tx,ty-(S?70:54),38,SOFT,{wt:500,fam:B,max:W-60-tx});if(o.streak>1)say(g,`${o.streak} days in a row`,tx,ty-4,38,SIG,{wt:600,fam:B,max:W-60-tx});
  const d=typeof o.day==='number'?`Photo set ${o.day}. `:'';say(g,d+'Same photos for everyone. Beat me.',60,ty+(S?88:94),40,'#fff',{wt:600,fam:B,max:W-120});foot(g,F);grain(g,W,H)}

/* ---------- the layer ---------- */
const IC={x:'M5 5L19 19M19 5L5 19',share:'M12 15V3M7 8L12 3L17 8M5 12V21H19V12',save:'M12 3V15M7 10L12 15L17 10M4 20H20',link:'M10 7H4V17H10M14 7H20V17H14M8 12H16',mix:'M3 7H7L16 17H21M3 17H7L16 7H21M18 4L21 7L18 10M18 14L21 17L18 20'};
const ic=n=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${IC[n]}"/></svg>`;
let css,cur=null;
const style=()=>css||(css=new Promise((ok,no)=>{const l=document.createElement('link'),bad=()=>{css=null;l.remove();no(new Error('share.css'))},t=setTimeout(bad,12000);l.rel='stylesheet';l.href=url('share.css');l.onload=()=>{clearTimeout(t);ok()};l.onerror=()=>{clearTimeout(t);bad()};document.head.append(l)}));
// side by side: desktop, and a phone held sideways (the same words stand in share.css)
const WIDE='(min-width:900px),(min-width:600px) and (max-height:520px) and (orientation:landscape)';
const SIZES={poster:['Poster',1620],post:['Post',1350],story:['Story',1920]};
function shut(){const c=cur;if(!c)return null;cur=null;for(const t of[c.enc,c.soon,c.slow])clearTimeout(t);removeEventListener('keydown',c.key,true);c.ro.disconnect();c.off.forEach(e=>e.inert=false);c.el.remove();if(c.back?.isConnected)c.back.focus({preventScroll:true});return c}
let ask=0,due=null; // a layer that is still waiting for its style can be closed too
export function close(){ask++;const w=due;due=null;(shut()?.api||w)?.close?.()}

export async function open(what,arg,a){const my=++ask;due=a;try{await style()}catch(e){if(my!==ask)return;due=null;throw e}if(my!==ask)return;due=null;shut();api=a;const esc=a.esc||(s=>s),J=setup(what,arg||{},a,esc);if(!J)return a.close?.();
  const el=document.createElement('div');el.className='ov';el.id='ov-share';el.dataset.what=what;el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-labelledby','sh-t');
  el.innerHTML=`<div class="sh-h"><h2 id="sh-t">${J.title}</h2><button class="sq" data-x aria-label="Close">${ic('x')}</button></div><div class="sh-m"><div class="sh-p"><canvas role="img" aria-label="Your picture"></canvas><p class="sh-w" role="status"></p></div><div class="sh-c">${J.html||''}<div class="pick sh-z" role="group" aria-label="Size of the picture">${J.sizes.map(z=>`<button data-z="${z}" aria-pressed="${z===J.sizes[0]}">${SIZES[z][0]}</button>`).join('')}${J.hide!=null?`<button class="sh-t" data-h role="switch" aria-checked="${J.hide}"><i aria-hidden="true"></i>${J.hideLabel||'Hide the place'}</button>`:''}</div></div></div><div class="sh-f"><button class="btn" data-s>${ic('share')}<span>Share</span></button><button class="ic" data-d>${ic('save')}Save</button><button class="ic" data-l>${ic('link')}Link</button></div>`;
  const me=cur={api:a,el,back:document.activeElement,off:[...document.body.children].filter(e=>!e.inert&&e.id!=='toast'&&!/SCRIPT|STYLE|LINK/.test(e.tagName))};me.off.forEach(e=>e.inert=true);document.body.append(el);
  const $=q=>el.querySelector(q),$$=q=>[...el.querySelectorAll(q)],cv=$('canvas'),pv=$('.sh-p');let size=J.sizes[0],turn=0,ready=null,fail=false,busy=null,told=false;
  const place=()=>{const H=SIZES[size][1],wide=matchMedia(WIDE).matches,w=pv.clientWidth,film=what==='film'&&!wide,h=film?Math.max(260,innerHeight*.5):Math.max(wide?200:220,pv.clientHeight),k=Math.min(w/W,h/H);cv.style.width=Math.floor(W*k)+'px';cv.style.height=Math.floor(H*k)+'px'};
  const encode=()=>new Promise(r=>cv.toBlob(b=>r(b&&new File([b],J.file()+'.jpg',{type:'image/jpeg'})),'image/jpeg',.92));
  const note=on=>{if(!on){clearTimeout(me.slow);me.slow=0}$('.sh-w').textContent=on?'Drawing your picture':'';cv.setAttribute('aria-busy',on)};
  const paint=()=>me.job=(async()=>{if(cur!==me)return;const n=++turn,H=SIZES[size][1],t0=performance.now(),l0=lost;ready=null;fail=false;clearTimeout(me.enc);clearTimeout(me.soon);me.soon=0;me.slow||=setTimeout(note,250,true);place();let c,g;
    try{[c,g]=board(W,H);g.textBaseline='alphabetic';await J.draw(g,H)}catch(e){if(n!==turn||cur!==me)return;console.warn('Picture:',e);fail=true;note(false);return a.toast('That picture did not work.','Try again',paint)}
    if(n!==turn||cur!==me)return;note(false);cv.width=W;cv.height=H;cv.getContext('2d').drawImage(c,0,0);cv.setAttribute('aria-label',J.alt());cv.dataset.ok=n;cv.dataset.ms=Math.round(performance.now()-t0);
    if(lost===l0)told=false;else if(!told){told=true;a.toast('A picture did not load.','Try again',()=>{told=false;paint()})}
    // The file is made ready in advance: phones only allow sharing right after the press.
    me.enc=setTimeout(async()=>{const f=await encode();if(n===turn&&!me.soon)ready=f},260)})();
  paint.later=()=>{ready=null;clearTimeout(me.soon);me.soon=setTimeout(paint,180)};
  // Always the file of the newest picture. null: there is none. undefined: the layer was closed while waiting.
  const file=async()=>{for(;;){if(me.soon)paint();const j=me.job,old=()=>j!==me.job||me.soon;await j;if(cur!==me)return;if(old())continue;if(fail||!cv.dataset.ok)return null;const f=ready||await encode();if(cur!==me)return;if(old())continue;return ready=f}};
  const put=f=>{const l=document.createElement('a');l.href=URL.createObjectURL(f);l.download=f.name;l.click();setTimeout(()=>URL.revokeObjectURL(l.href),9000);a.toast('Picture saved')};
  // One thing at a time. A share sheet that never answers gives the buttons back after a while.
  const run=async(b,fn)=>{if(busy||cur!==me)return;const mine=busy={},free=()=>{if(busy===mine)busy=null;b.removeAttribute('aria-busy')},t=setTimeout(free,15000);b.setAttribute('aria-busy','true');try{await fn()}finally{clearTimeout(t);free()}};
  const got=async fn=>{const f=await file();if(f)return fn(f);if(f===null)a.toast('The picture is not ready.','Try again',paint)};
  const send=again=>got(async f=>{const[t,u]=J.link();if(!navigator.canShare?.({files:[f]}))return put(f);try{await navigator.share({files:[f],text:t+' '+u})}catch(e){if(/Abort|InvalidState/.test(e.name))return;if(e.name==='NotAllowedError'&&!again)return a.toast('Picture ready.','Share',()=>run(sb,()=>send(true)));put(f)}});
  const link=async()=>{const[t,u]=J.link();if(navigator.share&&matchMedia('(pointer:coarse)').matches)try{return await navigator.share({text:t,url:u})}catch(e){if(/Abort|InvalidState/.test(e.name))return}
    try{await navigator.clipboard.writeText(t+' '+u);a.toast('Link copied. Paste it to a friend.')}catch{const x=document.createElement('textarea');x.value=t+' '+u;x.className='sr';el.append(x);x.select();let ok;try{ok=document.execCommand('copy')}catch{}x.remove();$('[data-l]').focus();a.toast(ok?'Link copied. Paste it to a friend.':u)}};
  const sb=$('[data-s]'),db=$('[data-d]'),lb=$('[data-l]');$('[data-x]').onclick=close;sb.onclick=()=>run(sb,()=>send());db.onclick=()=>run(db,()=>got(put));lb.onclick=()=>run(lb,link);
  $$('[data-z]').forEach(b=>b.onclick=()=>{size=b.dataset.z;$$('[data-z]').forEach(x=>x.setAttribute('aria-pressed',x===b));paint()});
  if($('[data-h]'))$('[data-h]').onclick=e=>{J.hide=!J.hide;e.currentTarget.setAttribute('aria-checked',J.hide);paint()};
  J.wire?.(el,paint);
  me.key=e=>{if(cur!==me)return;if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close()}};addEventListener('keydown',me.key,true);
  me.ro=new ResizeObserver(place);me.ro.observe(pv);$('[data-x]').focus({preventScroll:true});paint()}

function setup(what,arg,a,esc){const car=s=>{s=s?.slug||s;return s?a.cars.find(c=>c.slug===s):null};
  if(what==='lights')return{title:'My map in lights',sizes:['post','story'],draw:drawLights,file:()=>'my-leonida-in-lights',alt:()=>`Map of the island at night. ${num(a.lights().length)} places found, each one a light.`,link:()=>[`I found ${num(a.lights().length)} places in GTA 6. How many have you got?`,a.link('')]};
  if(what==='gamecard')return{title:'My result',sizes:['post','story'],draw:(g,H)=>drawGame(g,H,arg),file:()=>'where-in-leonida',alt:()=>`Where in Leonida? ${num(arg.total)} points. ${arg.rank||''}`,link:()=>[`I got ${num(arg.total)} points in "Where in Leonida?". Same photos for everyone. Beat me:`,a.link('play')]};
  if(what==='card'){const at=q=>{const ok=Number.isFinite(q.x)&&Number.isFinite(q.y);return{...q,n:String(q.n||'').trim(),x:ok?q.x:null,y:ok?q.y:null}},c=car(arg.car),p=!c&&arg.place?at(arg.place):null,s=!c&&!p&&arg.secret?at(arg.secret):null,q=c||p||s;if(!q)return null;
    const J={title:c?'Show it off':s?'Share this secret':'Share this place',sizes:['post','story'],hide:q.x!=null?!!s||!!arg.hide:null,draw:(g,H)=>drawCard(g,H,{car:c,place:p,secret:s,hide:hid(),name:label()}),file:()=>'leonida-'+(hid()&&p?'spot':label().toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'picture'),alt:()=>c?`${c.n}. ${hid()?'I found it. Can you?':'With speed, tracker and where to find it.'}`:label()+(hid()?s?'. I know how. Do you?':'. I found it. Can you?':''),
      link:()=>c?[hid()?`I found the ${c.n} in GTA 6. Can you?`:`${c.n} in GTA 6${c.spd!=null?', speed '+c.spd.toFixed(1):''}. Here is where to find it:`,c.page?a.page('cars',c.n):a.link('car/'+c.slug)]:s?[s.n?`I know the secret "${label()}" in GTA 6. Do you?`:'I know a secret in GTA 6. Do you?',s.n&&label()===s.n?a.page('secrets',s.n):a.link(arg.hash||'secrets')]:hid()||!p.n?['I found this place in GTA 6. Can you?',a.link('')]:[`${p.n} in GTA 6. Here is where it is:`,a.link(arg.hash||p.hash||'')]},
      hid=()=>J.hide??!!s,label=()=>c?c.n:s?(hid()?SECRET[s.n]||clean(s.n):s.n)||'A secret spot':(hid()?!mark(p)&&clean(p.n):p.n)||'Where is this?';return J}
  if(what!=='film')return null;
  // stored or passed values may be old or broken
  const old=a.store('film'),S={time:'dusk',star:a.store('name'),...old&&typeof old==='object'?old:{}},ix=(v,n)=>{v=Math.trunc(+v)||0;return(v%n+n)%n};S.t=ix(arg.t??S.t,TITLES.length);S.g=ix(arg.g??S.g,TAGS.length);if(LIGHT[arg.time])S.time=arg.time;if(!LIGHT[S.time])S.time='dusk';S.star=String(arg.star||S.star||'').slice(0,18);
  const cuts=a.cars.filter(c=>c.cut),want=car(arg.car),was=cuts.find(c=>c.slug===S.car);let C=want?.cut?want:was||cuts.find(c=>c.slug==='mojito-tempesta')||cuts[0];if(!C)return null;if(want?.cut&&C!==was)S.place=null;if(arg.place!=null)S.place=+arg.place;
  const home=()=>backdrop(C,C.x,C.y);let M=S.place!=null&&a.marks.find(m=>m.i===S.place);S.picked=!!M;M=M||home();const town=()=>near(towns(90),M.x,M.y)[0]?.n||'Leonida',keep=()=>{a.store('film',{t:S.t,g:S.g,time:S.time,car:C.slug,place:S.picked?M.i:null})};
  const o=()=>({car:C,place:M,town:town(),t:S.t,g:S.g,time:S.time,star:S.star.trim()});
  const cb=c=>`<button data-c="${c.slug}" aria-pressed="${c===C}" aria-label="${esc(c.n)}" title="${esc(c.n)}" tabindex="${c===C?0:-1}"><img loading="lazy" decoding="async" src="${url('car/'+c.cut[0]+'.webp')}" alt=""></button>`,
    pb=m=>`<button class="ph" data-m="${m.i}" aria-pressed="${m===M}" aria-label="${esc(m.n)}" title="${esc(m.n)}" tabindex="${m===M?0:-1}"><img loading="lazy" decoding="async" src="${url('th/'+m.f)}" alt=""></button>`;
  const first=GROUND.map(n=>a.marks.find(m=>m.n===n)).filter(Boolean),places=[...new Set([M,...first,...a.marks])];
  return{title:'Your film poster',sizes:['poster','post','story'],draw:(g,H)=>drawFilm(g,H,o()),file:()=>'leonida-film',alt:()=>`Film poster. ${TITLES[S.t%TITLES.length](shortName(C.n),town()).join(' ')}. Starring ${S.star.trim()||'you'}.`,
    link:()=>[`Now showing: "${TITLES[S.t%TITLES.length](shortName(C.n),town()).join(' ')}", starring ${S.star.trim()||'me'}. Make your own GTA 6 film poster:`,a.link('film')],
    html:`<div class="sh-n"><label><span>Starring</span><input id="sh-n" maxlength="18" placeholder="Your name" autocomplete="off" autocapitalize="words" enterkeyhint="done" value="${esc(S.star)}"></label><button class="btn two" data-mix>${ic('mix')}<span>Another title</span></button></div>
<h3>With <em data-cn></em></h3><div class="sh-s" data-cars role="group" aria-label="Choose the car">${[C].map(cb).join('')}</div><h3>Filmed at <em data-mn></em></h3><div class="sh-s" data-pl role="group" aria-label="Choose the place">${places.map(pb).join('')}</div><h3>Light</h3><div class="pick" role="group" aria-label="Light">${[['day','Day'],['dusk','Sunset'],['night','Night']].map(t=>`<button data-t="${t[0]}" aria-pressed="${S.time===t[0]}">${t[1]}</button>`).join('')}</div><h3>Size</h3>`,
    wire(el,paint){const $=q=>el.querySelector(q),names=()=>{$('[data-cn]').textContent=C.n;$('[data-mn]').textContent=M.n},press=(box,b)=>box.querySelectorAll('button').forEach(x=>{const on=x===b;x.setAttribute('aria-pressed',on);x.tabIndex=on?0:-1});names();keep();
      const cars=$('[data-cars]'),pl=$('[data-pl]');if(want&&!want.cut)a.toast(`No poster picture of the ${want.n} yet. Pick another car.`);
      for(const box of[cars,pl])box.addEventListener('error',e=>{const b=e.target.closest('button');if(!b)return;b.textContent=b.title;b.classList.add('tx')},true);
      fetch(url('cuts.json')).then(r=>r.json()).catch(()=>({})).then(j=>{const best=j.best||[],rank=c=>{const i=best.indexOf(c.n);return i<0?999:i};const l=cuts.filter(c=>c!==C).sort((p,q)=>rank(p)-rank(q));cars.insertAdjacentHTML('beforeend',l.map(cb).join(''))});
      cars.onclick=e=>{const b=e.target.closest('button');if(!b)return;C=car(b.dataset.c);if(!S.picked){M=home();press(pl,pl.querySelector(`[data-m="${M.i}"]`))}press(cars,b);names();keep();paint()};
      pl.onclick=e=>{const b=e.target.closest('button');if(!b)return;M=a.marks.find(m=>m.i===+b.dataset.m);S.picked=true;press(pl,b);names();keep();paint()};
      for(const box of[cars,pl])box.onkeydown=e=>{const d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key];if(!d)return;const l=[...box.children],n=l[(l.indexOf(document.activeElement)+d+l.length)%l.length];e.preventDefault();n.focus();n.scrollIntoView({block:'nearest',inline:'center'})};
      $('[data-mix]').onclick=()=>{S.t=(S.t+1)%TITLES.length;S.g=(S.g+5)%TAGS.length;keep();paint()};
      el.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{S.time=b.dataset.t;el.querySelectorAll('[data-t]').forEach(x=>x.setAttribute('aria-pressed',x===b));keep();paint()});
      const n=$('#sh-n');n.oninput=()=>{S.star=n.value;a.store('name',n.value.trim());paint.later()};n.onkeydown=e=>{if(e.key==='Enter')n.blur()}}}}
