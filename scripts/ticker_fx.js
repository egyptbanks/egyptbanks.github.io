<script>
(function(){
  var NAMES={USD:["الدولار الأمريكي","US Dollar"],EUR:["اليورو","Euro"],SAR:["الريال السعودي","Saudi Riyal"],AED:["الدرهم الإماراتي","UAE Dirham"]};
  var ORDER=["USD","EUR","SAR","AED"];
  var MO={"يناير":"Jan","فبراير":"Feb","مارس":"Mar","أبريل":"Apr","ابريل":"Apr","مايو":"May","يونيو":"Jun","يوليو":"Jul","أغسطس":"Aug","اغسطس":"Aug","سبتمبر":"Sep","أكتوبر":"Oct","اكتوبر":"Oct","نوفمبر":"Nov","ديسمبر":"Dec"};
  var NA="غير متاح",URL0="https://www.banquemisr.com/ar-EG/CAPITAL-MARKETS/Exchange-Rates-and-Currencies";
  var st=document.createElement("style");
  st.textContent="#news-ticker .fx-en{display:none}html.lang-en #news-ticker .fx-ar{display:none}html.lang-en #news-ticker .fx-en{display:inline}#news-ticker a[data-fx]{color:#F6E3A1}";
  document.head.appendChild(st);
  function pair(c){var p=(c&&(c.cash||c))||{};return {b:p.buy||NA,s:p.sell||NA}}
  function html(code,bm){
    if(code==="HDR"){
      var m=String(bm.timestamp||"").match(/\((\d{1,2})\s+(\S+)\s+(\d{4})\s*-\s*(\d{2}:\d{2})\)/);
      var ar="أسعار بنك مصر اليوم (بنكنوت)"+(m?" • نشرة "+m[1]+" "+m[2]+" "+m[4]:"");
      var en="Banque Misr banknote rates today"+(m?" • bulletin "+m[1]+" "+(MO[m[2]]||"")+" "+m[4]:"");
      return '<span class="fx-ar">'+ar+'</span><span class="fx-en">'+en+'</span>';
    }
    var c=(bm.currencies||[]).filter(function(x){return x.code===code})[0],p=pair(c);
    var n=NAMES[code];
    return '<span class="fx-ar">'+n[0]+": شراء "+(p.b===NA?NA:p.b)+" | بيع "+(p.s===NA?NA:p.s)+'</span><span class="fx-en">'+n[1]+": Buy "+(p.b===NA?"N/A":p.b)+" | Sell "+(p.s===NA?"N/A":p.s)+'</span>';
  }
  function node(code,bm){var a=document.createElement("a");a.href=bm.sourceUrl&&/^https:/.test(bm.sourceUrl)?bm.sourceUrl:URL0;a.target="_blank";a.rel="noopener noreferrer";a.title="بنك مصر";a.setAttribute("data-fx",code);a.innerHTML=html(code,bm);return a}
  function load(){return fetch("./data/knowledge_base.json?t="+Date.now(),{cache:"no-store"}).then(function(r){return r.json()}).then(function(d){return d&&d.fxRates&&d.fxRates.BM&&d.fxRates}).catch(function(){return null})}
  function init(fx,tries){
    var track=document.getElementById("nt-track"),view=document.getElementById("nt-view");
    if(!track||!view)return;
    if(!track.children.length){if(tries<60)setTimeout(function(){init(fx,tries+1)},250);return}
    var bm=fx.BM,kids=[].slice.call(track.children),news=kids.slice(0,kids.length/2);
    var set=["HDR"].concat(ORDER).map(function(c){return node(c,bm)}).concat(news);
    track.innerHTML="";set.forEach(function(n){track.appendChild(n)});set.forEach(function(n){track.appendChild(n.cloneNode(true))});
    var rmo=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    track.style.setProperty("--nt-dur",Math.max(20,Math.round(track.scrollWidth/2/(rmo?30:55)))+"s");
    var last=JSON.stringify(bm);
    setInterval(function(){load().then(function(f){
      if(!f)return;var s=JSON.stringify(f.BM);if(s===last)return;last=s;
      [].forEach.call(document.querySelectorAll("#nt-track a[data-fx]"),function(a){a.innerHTML=html(a.getAttribute("data-fx"),f.BM);a.href=f.BM.sourceUrl&&/^https:/.test(f.BM.sourceUrl)?f.BM.sourceUrl:URL0});
      try{if(typeof KNOWLEDGE_BASE!=="undefined"&&KNOWLEDGE_BASE){KNOWLEDGE_BASE.fxRates=f;var sel=document.getElementById("fx-bank-select");renderFxRates(sel&&sel.value?sel.value:"BM")}}catch(e){}
    })},180000);
  }
  load().then(function(f){if(f)init(f,0)});
})();
</script>
