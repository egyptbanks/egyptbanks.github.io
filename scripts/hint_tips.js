<script>
/* 1 Dec: the small hint sentences under steps 1-5 in the planner are removed from view (user request); step 1 keeps the same 8px gap as the others */
(function(){
  var labels=[document.getElementById("cur-title"),document.querySelector('label[for="amount-input"]')];
  document.querySelectorAll("#plan-section label").forEach(function(l){var t=l.textContent.trim();if(/^[34]\./.test(t))labels.push(l)});
  labels.push(document.querySelector('label[for="bank-select"]'));
  labels.forEach(function(l){
    if(!l)return;
    var p=l.nextElementSibling; while(p&&p.tagName!=="P")p=p.nextElementSibling;
    if(!p)return;
    p.style.display="none";
    if(l.id==="cur-title")l.style.marginBottom=".5rem";
  });
})();

(function(){
  var st=document.createElement("style");
  st.textContent=".rb-box{position:relative}.rb-info{position:absolute;top:.5rem;left:.5rem;width:1.3rem;height:1.3rem;border-radius:9999px;border:1.5px solid #D1D5DB;background:#fff;color:#9CA3AF;font-weight:700;font-style:italic;font-family:Georgia,"Times New Roman",serif;font-size:.85rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;box-shadow:none}html.lang-en .rb-info{left:auto;right:.5rem}.rb-info[aria-expanded=true]{border-color:#9CA3AF;color:#6B7280}.rb-box>span:first-of-type{padding-left:1.8rem}html.lang-en .rb-box>span:first-of-type{padding-left:0;padding-right:1.8rem}.rb-bubble{position:absolute;top:calc(100% + 6px);left:.5rem;z-index:50;max-width:88%;width:max-content;background:#fff;color:#6B7280;border:1px solid #D1D5DB;border-radius:.75rem;padding:.5rem .7rem;font-size:.75rem;font-weight:400;line-height:1.5;text-align:start;pointer-events:none}html.lang-en .rb-bubble{left:auto;right:.5rem}";
  st.textContent+=".rb-box[class*=bg-gold-soft] .rb-info{border-color:#DCC47E;background:#FFFDF6;color:#B8941F}.rb-box[class*=bg-gold-soft] .rb-info[aria-expanded=true]{border-color:#C59B27;color:#9A7A15}.rb-box[class*=bg-gold-soft] .rb-bubble{background:#FFFDF6;border-color:#DCC47E;color:#7A6420}";
  document.head.appendChild(st);
  function closeAll(){document.querySelectorAll(".rb-bubble").forEach(function(b){b.remove()});document.querySelectorAll(".rb-info[aria-expanded=true]").forEach(function(x){x.setAttribute("aria-expanded","false")})}
  document.addEventListener("click",function(e){
    var b=e.target.closest&&e.target.closest(".rb-info");
    if(!b){closeAll();return}
    e.stopPropagation();
    var open=b.getAttribute("aria-expanded")==="true";
    closeAll();
    if(open)return;
    var box=b.closest(".rb-box"),t=box.querySelector(".rb-text");
    var d=document.createElement("div");d.className="rb-bubble";d.setAttribute("role","tooltip");d.textContent=t?t.textContent.trim():"";
    box.appendChild(d);b.setAttribute("aria-expanded","true");
    var br=box.getBoundingClientRect(),dh=d.getBoundingClientRect().height;
    if(br.bottom+6+dh>window.innerHeight&&br.top-6-dh>0){d.style.top="auto";d.style.bottom="calc(100% + 6px)"}
  });
})();

(function(){
  /* 1 Dec: the calculation-method line in the expected-return box moves behind the same gray info mark */
  var re=/^\s*(طريقة الحساب|Calculation)/,q=0;
  function run(){
    q=0;
    document.querySelectorAll("span.leading-relaxed:not(.rb-text)").forEach(function(s){
      if(!re.test(s.textContent))return;
      var box=s.parentElement;if(!box||box.querySelector(".rb-info"))return;
      box.classList.add("rb-box");s.classList.add("rb-text");s.style.display="none";
      var b=document.createElement("button");b.type="button";b.className="rb-info";b.setAttribute("aria-expanded","false");b.setAttribute("aria-label","طريقة الحساب / Calculation");b.textContent="i";
      box.insertBefore(b,box.firstChild);
    });
  }
  new MutationObserver(function(){if(!q){q=1;requestAnimationFrame(run)}}).observe(document.body,{childList:true,subtree:true});
  run();
})();
</script>
<script>
/* 1 Dec: the "(يرتفع)" / "(rising)" marker is removed from tier lines and tier rows (user request); the rate-box wording "(يرتفع بزيادة الرصيد)" is a different phrase and stays */
(function(){
  var re=/\s*[\(（](?:يرتفع|rising)[\)）]/g,q=0;
  function run(){q=0;var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;
    while((n=w.nextNode())){var v=n.nodeValue;if(v&&(v.indexOf("يرتفع)")>-1||v.indexOf("(rising)")>-1)){var r=v.replace(re,"");if(r!==v)n.nodeValue=r}}}
  new MutationObserver(function(){if(!q){q=1;requestAnimationFrame(run)}}).observe(document.body,{childList:true,subtree:true});
  run();
})();
</script>
