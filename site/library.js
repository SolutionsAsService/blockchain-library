(function(){
var $=function(i){return document.getElementById(i)},res=$('res'),cnt=$('count'),more=$('more'),PER=40,shown=PER,all=[],cur=[];
var VIEW='https://mozilla.github.io/pdf.js/web/viewer.html?file=',RAW='https://raw.githubusercontent.com/SolutionsAsService/Blockchain/master/',BLOB='https://github.com/SolutionsAsService/Blockchain/blob/master/';
var TOP={"bitcoin": {"n": "Bitcoin", "g": "<circle cx=\"6\" cy=\"6\" r=\"5\"/>"}, "ethereum": {"n": "Ethereum & smart contracts", "g": "<path d=\"M6 .5 11.5 6 6 11.5.5 6z\"/>"}, "consensus": {"n": "Consensus & fault tolerance", "g": "<path d=\"M6 .8 11.4 10.8H.6z\"/>"}, "scaling": {"n": "Scaling & interoperability", "g": "<rect x=\"1\" y=\"1\" width=\"10\" height=\"10\"/>"}, "privacy": {"n": "Privacy & cryptography", "g": "<path d=\"M6 .5 10.8 3.2v5.6L6 11.5 1.2 8.8V3.2z\"/>"}, "security": {"n": "Attacks & security", "g": "<path d=\"M4 .8h4v3.2h3.2v4H8v3.2H4V8H.8V4H4z\"/>"}, "platforms": {"n": "Platforms & whitepapers", "g": "<path d=\"M6 .5 7.6 4.4 11.8 4.6 8.5 7.2 9.6 11.3 6 9 2.4 11.3 3.5 7.2.2 4.6 4.4 4.4z\"/>"}, "industry": {"n": "Finance, industry & policy", "g": "<path d=\"M1 1h10v3H1zM1 6h10v3H1z\"/>"}, "foundations": {"n": "Foundations & guides", "g": "<circle cx=\"6\" cy=\"6\" r=\"4.2\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2.2\"/>"}};
var st={q:'',t:[],y0:'',y1:'',len:'',sort:'rel'};
function enc(p){return p.split('/').map(encodeURIComponent).join('/')}
function mb(b){return b>=1e5?(b/1e6).toFixed(1)+' MB':Math.max(1,Math.round(b/1e3))+' KB'}
function readHash(){var h=location.hash.replace(/^#/,'');var o={};h.split('&').forEach(function(kv){var a=kv.split('=');if(a[0])o[a[0]]=decodeURIComponent((a[1]||'').replace(/\+/g,' '))});
 st.q=o.q||'';st.t=o.t?o.t.split(','):[];st.y0=o.y0||'';st.y1=o.y1||'';st.len=o.len||'';st.sort=o.sort||(st.q?'rel':'az')}
function writeHash(){var a=[];if(st.q)a.push('q='+encodeURIComponent(st.q));if(st.t.length)a.push('t='+st.t.join(','));if(st.y0)a.push('y0='+st.y0);if(st.y1)a.push('y1='+st.y1);if(st.len)a.push('len='+st.len);if(st.sort!=='az'&&st.sort!=='rel')a.push('sort='+st.sort);
 history.replaceState(null,'',a.length?'#'+a.join('&'):location.pathname)}
function syncControls(){$('q').value=st.q;$('y0').value=st.y0;$('y1').value=st.y1;$('len').value=st.len;$('sort').value=st.sort;
 [].forEach.call(document.querySelectorAll('#tl input'),function(c){c.checked=st.t.indexOf(c.value)>-1})}
function lenOk(p){var n=p.p||0;switch(st.len){case's':return n<=10;case'm':return n>10&&n<=30;case'l':return n>30&&n<=100;case'x':return n>100}return true}
function run(){var terms=st.q.toLowerCase().split(/\s+/).filter(Boolean);
 cur=all.filter(function(p){
  if(st.t.length&&st.t.indexOf(p.topic)<0)return false;
  if(st.y0&&(!p.y||p.y<+st.y0))return false;if(st.y1&&(!p.y||p.y>+st.y1))return false;if(!lenOk(p))return false;
  for(var i=0;i<terms.length;i++){if(p.hay.indexOf(terms[i])<0)return false}return true});
 cur.forEach(function(p){var s=0;terms.forEach(function(t){if(p.tl.indexOf(t)>-1)s+=5;if(p.hay.indexOf(t)>-1)s+=1});p.s=s+(st.t.length&&st.t.indexOf(p.topic)>-1?2:0)});
 var by={az:function(a,b){return a.tl<b.tl?-1:1},new:function(a,b){return (b.y||0)-(a.y||0)||(a.tl<b.tl?-1:1)},old:function(a,b){return (a.y||9999)-(b.y||9999)||(a.tl<b.tl?-1:1)},long:function(a,b){return (b.p||0)-(a.p||0)},rel:function(a,b){return b.s-a.s||(a.tl<b.tl?-1:1)}};
 cur.sort(by[st.sort]||by.az);shown=PER;draw()}
function draw(){res.replaceChildren();var part=cur.slice(0,shown);
 part.forEach(function(p){var li=document.createElement('li');li.className='paper';li.style.setProperty('--c','var(--h-'+p.topic+')');li.style.setProperty('--ci','var(--i-'+p.topic+')');
  var u=RAW+enc(p.path);
  li.innerHTML='<h3></h3><div class="meta"><span class="tag"></span><span class="y"></span><span class="pg"></span><span class="sz"></span></div><p></p><div class="acts"><a class="read" rel="noopener">Read</a><a download rel="noopener">Download</a><a rel="noopener">GitHub</a></div>';
  li.querySelector('h3').textContent=p.t;
  var tag=li.querySelector('.tag');tag.innerHTML='<svg class="gl" viewBox="0 0 12 12" aria-hidden="true" focusable="false" fill="currentColor">'+TOP[p.topic].g+'</svg>';tag.appendChild(document.createTextNode(TOP[p.topic].n));
  li.querySelector('.y').textContent=p.y?'c. '+p.y:'year n/a';li.querySelector('.pg').textContent=(p.p||'?')+' pp';li.querySelector('.sz').textContent=mb(p.b);
  li.querySelector('p').textContent=p.bl;var a=li.querySelectorAll('.acts a');
  a[0].href=VIEW+encodeURIComponent(u);a[1].href=u;a[2].href=BLOB+enc(p.path);a.forEach(function(x){var v=document.createElement('span');v.className='vh';v.textContent=': '+p.t;x.appendChild(v)});
  res.appendChild(li)});
 if(!cur.length){var e=document.createElement('li');e.className='empty';e.textContent='No paper matches. Loosen a filter or clear them all.';res.appendChild(e)}
 cnt.textContent='Showing '+part.length+' of '+cur.length+(cur.length===all.length?' papers':' matching papers (of '+all.length+')');
 more.hidden=shown>=cur.length}
function setFrom(){st.q=$('q').value.trim();st.t=[].map.call(document.querySelectorAll('#tl input:checked'),function(c){return c.value});st.y0=$('y0').value;st.y1=$('y1').value;st.len=$('len').value;st.sort=$('sort').value;writeHash();run()}
var tm;$('q').addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){if(st.sort!=='rel'&&!$('q').value&&false)return;setFrom()},120)});
['y0','y1','len','sort'].forEach(function(i){$(i).addEventListener('change',setFrom)});
$('tl').addEventListener('change',setFrom);
$('clear').addEventListener('click',function(){st={q:'',t:[],y0:'',y1:'',len:'',sort:'az'};syncControls();writeHash();run()});
more.addEventListener('click',function(){var n=shown;shown+=PER;draw();var li=res.children[n];if(li){var a=li.querySelector('a');if(a)a.focus({preventScroll:false})}});
var ft=$('ftoggle'),fl=$('filters');
function fsync(){if(innerWidth<=980){if(ft.getAttribute('aria-expanded')!=='true')fl.hidden=true}else fl.hidden=false}
ft.addEventListener('click',function(){var o=ft.getAttribute('aria-expanded')==='true';ft.setAttribute('aria-expanded',String(!o));fl.hidden=o;if(!o){var f1=fl.querySelector('input,select');if(f1)f1.focus()}});addEventListener('resize',fsync);fsync();
$('rnd').innerHTML='<button type="button" class="ghost" id="rb" style="min-height:44px">Random paper</button>';
$('rb').addEventListener('click',function(){var p=all[Math.floor(Math.random()*all.length)];st={q:'',t:[],y0:'',y1:'',len:'',sort:'az'};syncControls();$('q').value=p.t;setFrom()});
addEventListener('hashchange',function(){readHash();syncControls();run()});
fetch('data/papers.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){all=d.papers.map(function(p){p.tl=p.t.toLowerCase();p.hay=(p.t+' '+p.bl+' '+p.kw.join(' ')+' '+p.path).toLowerCase();return p});readHash();syncControls();run()}).catch(function(){cnt.textContent='The catalogue did not load. Try again, or use the topic pages.'});
})();