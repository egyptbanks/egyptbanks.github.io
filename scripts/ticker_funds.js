<script>
(function(){
  var MO=["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"],MOE=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  var URLF="https://www.banquemisr.com/ar-EG/CAPITAL-MARKETS/Mutual-Funds";
  var st=document.createElement("style");
  st.textContent="#news-ticker .fd-en{display:none}html.lang-en #news-ticker .fd-ar{display:none}html.lang-en #news-ticker .fd-en{display:inline}#news-ticker .fd-wrap{display:inline-flex}html:not(.lang-en) #news-ticker .fd-wrap{flex-direction:row-reverse}#news-ticker a[data-fund]{color:#F6E3A1}#news-ticker .fd-up{color:#8DF0B0;font-weight:800}#news-ticker .fd-dn{color:#FFA3A3;font-weight:800}#news-ticker .fd-eq{color:#F6E3A1;font-weight:800}#news-ticker .fd-nc{opacity:.75;font-size:.92em}#news-ticker .fd-na{opacity:.75;font-size:.92em}";
  document.head.appendChild(st);
  function dstr(s,en){var m=String(s||"").match(/^(\d{4})-(\d{2})-(\d{2})$/);return m?(+m[3])+" "+(en?MOE:MO)[+m[2]-1]+" "+m[1]:""}
  function cmp(f){if(f.noCmp)return "nc";var p=parseFloat(f.price),q=f.prevPrice==null?NaN:parseFloat(f.prevPrice);if(isNaN(p)||isNaN(q))return "na";return p>q?"up":p<q?"dn":"eq"}
  var AR={up:["▲","ارتفع"],dn:["▼","انخفض"],eq:["■","ثابت"],na:["","لا مقارنة بعد"],nc:["","لا مقارنة"]},EN={up:["▲","up"],dn:["▼","down"],eq:["■","unchanged"],na:["","no comparison yet"],nc:["","no comparison"]};
  var SYM={up:["▲","fd-up"],dn:["▼","fd-dn"],eq:["—","fd-eq"],na:["—","fd-eq"],nc:["—","fd-eq"]};
  /* 27 Dec 2026 (Mohamed, via main): the arrow belongs to the price, not to the fund name - "name: arrow price"
     instead of "arrow name: price". */
  function body(f,en){var c=cmp(f),t=SYM[c],name=en?f.en:f.ar,cur=en?f.curEn:f.cur;
    return name+": "+'<span class="'+t[1]+'">'+t[0]+"</span> "+f.price+" "+cur}
  function node(f,d){var a=document.createElement("a");a.href=d.sourceUrl&&/^https:/.test(d.sourceUrl)?d.sourceUrl:URLF;a.target="_blank";a.rel="noopener noreferrer";
    a.title=(f.noCmp?"لا مقارنة: "+f.noCmp+" | No comparison: "+f.noCmpEn:f.prevPrice?"السعر السابق المسجل: "+f.prevPrice+" بتاريخ "+dstr(f.prevDate)+" | Previous recorded price: "+f.prevPrice+" on "+dstr(f.prevDate,1):"لا يوجد سعر سابق مسجل للمقارنة | No previous recorded price to compare");
    a.setAttribute("data-fund",f.id);a.innerHTML='<span class="fd-ar">'+body(f,0)+'</span><span class="fd-en">'+body(f,1)+"</span>";return a}
  function hdr(d){var a=document.createElement("a");a.href=d.sourceUrl&&/^https:/.test(d.sourceUrl)?d.sourceUrl:URLF;a.target="_blank";a.rel="noopener noreferrer";a.setAttribute("data-fund","HDR");
    a.innerHTML='<span class="fd-ar">أسعار صناديق الاستثمار في بنك مصر اليوم</span><span class="fd-en">Banque Misr investment fund prices today</span>';return a}
  function load(){return fetch("../data/bm_funds.json",{cache:"no-cache"}).then(function(r){return r.json()}).then(function(d){return d&&d.funds&&d.funds.length&&d}).catch(function(){return null})}
  /* 27 Dec 2026 (Mohamed, via main): the four numbered funds lead the strip - first, second, third, fourth -
     and the rest follow by name. */
  var ORD={"الأول":1,"الثاني":2,"الثالث":3,"الرابع":4};
  function frank(f){var m=String(f.ar||"").match(/(الأول|الثاني|الثالث|الرابع)/);return m?ORD[m[1]]:99}
  function build(d){var w=document.createElement("span");w.className="fd-wrap";w.setAttribute("data-fundwrap","1");
    var fs=(d.funds||[]).slice().sort(function(a,b){var ra=frank(a),rb=frank(b);if(ra!==rb)return ra-rb;return String(a.ar||"").localeCompare(String(b.ar||""),"ar")});
    [hdr(d)].concat(fs.map(function(f){return node(f,d)})).forEach(function(n){w.appendChild(n)});return w}
  function init(d,tries){
    var track=document.getElementById("nt-track");if(!track)return;
    var ends=[].slice.call(track.querySelectorAll('a[data-fx="AED"]'));
    if(!ends.length){if(tries<80)setTimeout(function(){init(d,tries+1)},250);return}
    ends.forEach(function(end){end.parentNode.insertBefore(build(d),end.nextSibling)});
    var rmo=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    track.style.setProperty("--nt-dur",Math.max(20,Math.round(track.scrollWidth/2/(rmo?30:55)))+"s");
    /* 27 Dec 2026 (Mohamed, via main): the strip opened mid-cycle, so the first item was already half scrolled
       out, so the start offset is measured from the first fund row and the strip opens with that row whole at
       the edge nearest the date cell. 27 Dec 22:35 (his phone showed an empty dark bar): the first version ran
       the loop from that offset to offset+one copy, which pushed the last third of every cycle past the end of
       the track, so nothing was left to draw. The loop now travels exactly one copy with both ends inside the
       track, so the strip can never run off its own content. */
    var ntStart=function(){
      try{
        var vw=document.getElementById("nt-view");
        var firstFund=track.querySelector('[data-fundwrap] a[data-fund]:not([data-fund="HDR"])');
        if(!firstFund||!vw)return;
        var vr=vw.getBoundingClientRect(),fr=firstFund.getBoundingClientRect();
        var tx=0;
        try{tx=new DOMMatrixReadOnly(getComputedStyle(track).transform).m41||0}catch(e){}
        var copy=Math.round(track.scrollWidth/2),lo=-(track.scrollWidth-vw.clientWidth);
        var at=Math.min(0,Math.round(vr.right-20-(fr.right-tx))),af=at-copy;
        if(af<lo){af=lo;at=lo+copy}
        var ef=Math.min(0,Math.round(vr.left+20-(fr.left-tx))),et=ef-copy;
        if(et<lo){et=lo;ef=lo+copy}
        track.style.setProperty("--nt-from",af+"px");track.style.setProperty("--nt-to",at+"px");
        track.style.setProperty("--nt-fen",ef+"px");track.style.setProperty("--nt-ten",et+"px");
      }catch(e){}
    };
    ntStart();
    /* the webfont and the fund data land after the first build, so the offset is re-measured on the final widths */
    if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){ntStart()});
    setTimeout(ntStart,600);setTimeout(ntStart,1800);
    (function(){var ntT=0;window.addEventListener("resize",function(){clearTimeout(ntT);ntT=setTimeout(ntStart,250)})})();
    var last=JSON.stringify(d);
    setInterval(function(){load().then(function(f){if(!f)return;var s=JSON.stringify(f);if(s===last)return;last=s;
      [].forEach.call(document.querySelectorAll("#nt-track [data-fundwrap]"),function(a){a.parentNode.removeChild(a)});init(f,0)})},600000);
  }
  load().then(function(d){if(d)init(d,0)});
})();
</script>
