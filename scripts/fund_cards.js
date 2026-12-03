<script>
/* 4 Dec: Banque Misr fund cards on the homepage show the latest official unit price (data/bm_funds.json) with its date; the older reviewed price is labelled historical. Performance stays separate. */
(function(){
  var MAP={"bm-day-by-day":"Fund_04","bm-misr-daily-ci":"Fund_24","bm-first":"Fund_01","bm-second":"Fund_02","bm-third":"Fund_06","bm-fourth-hassn":"Fund_05","bm-omr":"Fund_03"};
  var MO=["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"],MOE=["January","February","March","April","May","June","July","August","September","October","November","December"];
  var st=document.createElement("style");st.textContent=".fc-en{display:none}html.lang-en .fc-ar{display:none}html.lang-en .fc-en{display:inline}";document.head.appendChild(st);
  var H=null;
  function ds(s,en){var m=String(s).match(/^(\d{4})-(\d{2})-(\d{2})$/);return m?(+m[3])+" "+(en?MOE:MO)[+m[2]-1]+" "+m[1]:s}
  function num(t){var m=String(t||"").match(/[\d.]+/);return m?m[0]:""}
  function apply(){
    if(!H)return;
    document.querySelectorAll("dd[data-fid]").forEach(function(dd){
      var slug=MAP[dd.getAttribute("data-fid")],h=slug&&H[slug];if(!h||!h.length||dd.getAttribute("data-fc"))return;
      var last=h[h.length-1],old=dd.textContent.trim(),oldn=num(old),cur=/دولار|يورو/.test(old)?"":"";
      var ar='<span class="fc-ar"><b>'+last.price+' جم</b><span style="display:block;font-size:10px;font-weight:600;color:#6B7280">بتاريخ '+ds(last.date,false)+' (الجدول الرسمي)</span>';
      var en='<span class="fc-en"><b>EGP '+last.price+'</b><span style="display:block;font-size:10px;font-weight:600;color:#6B7280">as of '+ds(last.date,true)+' (official table)</span>';
      if(oldn&&oldn!==last.price){
        ar+='<span style="display:block;font-size:10px;font-weight:600;color:#9CA3AF">سعر تاريخي: '+old+' (غير محدّث)</span>';
        en+='<span style="display:block;font-size:10px;font-weight:600;color:#9CA3AF">Historical price: '+oldn+' (not updated)</span>';
      }
      dd.innerHTML=ar+"</span>"+en+"</span>";dd.setAttribute("data-fc","1");dd.style.textAlign="end";
    });
  }
  function start(){
    var g=document.getElementById("funds-grid");if(!g)return;
    new MutationObserver(apply).observe(g,{childList:true});apply();
  }
  fetch("../data/bm_funds.json",{cache:"no-cache"}).then(function(r){return r.json()}).then(function(d){H=d&&d.history;start()}).catch(function(){});
})();
</script>
