<script>
(function(){
  var NAMES={USD:["الدولار الأمريكي","US Dollar"],EUR:["اليورو","Euro"],SAR:["الريال السعودي","Saudi Riyal"],AED:["الدرهم الإماراتي","UAE Dirham"]};
  var ORDER=["USD","EUR","SAR","AED"];
  var MO={"يناير":"Jan","فبراير":"Feb","مارس":"Mar","أبريل":"Apr","ابريل":"Apr","مايو":"May","يونيو":"Jun","يوليو":"Jul","أغسطس":"Aug","اغسطس":"Aug","سبتمبر":"Sep","أكتوبر":"Oct","اكتوبر":"Oct","نوفمبر":"Nov","ديسمبر":"Dec"};
  var NA="غير متاح",URL0="https://www.banquemisr.com/ar-EG/CAPITAL-MARKETS/Exchange-Rates-and-Currencies";
  var st=document.createElement("style");
  st.textContent="#news-ticker .fx-en{display:none}html.lang-en #news-ticker .fx-ar{display:none}html.lang-en #news-ticker .fx-en{display:inline}#news-ticker a[data-fx]{color:#F6E3A1}#news-ticker .fx-wrap{display:inline-flex}html:not(.lang-en) #news-ticker .fx-wrap{flex-direction:row-reverse}#news-ticker .fx-up{color:#8DF0B0;font-weight:800}#news-ticker .fx-dn{color:#FFA3A3;font-weight:800}#news-ticker .fx-eq{color:#F6E3A1;font-weight:800}";
  document.head.appendChild(st);
  function pair(c){var p=(c&&(c.cash||c))||{};return {b:p.buy||NA,s:p.sell||NA}}
  function html(code,bm){
    if(code==="HDR")return '<span class="fx-ar">أسعار العملات في بنك مصر</span><span class="fx-en">Banque Misr currency rates</span>';
    var c=(bm.currencies||[]).filter(function(x){return x.code===code})[0],p=pair(c),pv=((c&&c.prev&&c.prev.cash)||{});
    var n=NAMES[code];
    function ar(v,q){var x=parseFloat(v),y=q==null?NaN:parseFloat(q);if(isNaN(x)||isNaN(y)||x===y)return '<span class="fx-eq">\u2014</span> ';return x>y?'<span class="fx-up">\u25B2</span> ':'<span class="fx-dn">\u25BC</span> '}
    var B=p.b===NA?NA:ar(p.b,pv.buy)+p.b,S=p.s===NA?NA:ar(p.s,pv.sell)+p.s,Be=p.b===NA?"N/A":ar(p.b,pv.buy)+p.b,Se=p.s===NA?"N/A":ar(p.s,pv.sell)+p.s;
    return '<span class="fx-ar">'+n[0]+": شراء "+B+" | بيع "+S+'</span><span class="fx-en">'+n[1]+": Buy "+Be+" | Sell "+Se+'</span>';
  }
  function node(code,bm){var a=document.createElement("a");a.href=bm.sourceUrl&&/^https:/.test(bm.sourceUrl)?bm.sourceUrl:URL0;a.target="_blank";a.rel="noopener noreferrer";a.title="بنك مصر";a.setAttribute("data-fx",code);a.innerHTML=html(code,bm);return a}
  function load(){return fetch("./data/knowledge_base.json",{cache:"no-cache"}).then(function(r){return r.json()}).then(function(d){return d&&d.fxRates&&d.fxRates.BM&&d.fxRates}).catch(function(){return null})}
  function init(fx,tries){
    var track=document.getElementById("nt-track"),view=document.getElementById("nt-view");
    if(!track||!view)return;
    if(!track.children.length){if(tries<60)setTimeout(function(){init(fx,tries+1)},250);return}
    var bm=fx.BM,kids=[].slice.call(track.children),news=kids.slice(0,kids.length/2);
    var w=document.createElement("span");w.className="fx-wrap";["HDR"].concat(ORDER).forEach(function(c){w.appendChild(node(c,bm))});var set=[w].concat(news);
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
