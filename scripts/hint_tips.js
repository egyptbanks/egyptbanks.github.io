<script>
/* 1 Dec: step hints (1-5 in the planner) are folded behind a gold "!" button next to each heading */
(function(){
  var labels=[document.getElementById("cur-title"),document.querySelector('label[for="amount-input"]')];
  document.querySelectorAll("#plan-section label").forEach(function(l){var t=l.textContent.trim();if(/^[34]\./.test(t))labels.push(l)});
  labels.push(document.querySelector('label[for="bank-select"]'));
  var st=document.createElement("style");
  st.textContent=".hint-wrap{display:flex;align-items:center;gap:.4rem}.hint-btn{flex:none;width:1.4rem;height:1.4rem;border-radius:9999px;border:0;background:linear-gradient(145deg,#F6D365,#D4A017);color:#4A3200;font-weight:800;font-size:.85rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;font-family:inherit;box-shadow:0 1px 3px rgba(150,110,0,.45),inset 0 1px 0 rgba(255,255,255,.55);transition:transform .15s,box-shadow .15s}.hint-btn:active{transform:scale(.92)}.hint-btn[aria-expanded=true]{box-shadow:0 0 0 3px rgba(212,160,23,.35),0 1px 3px rgba(150,110,0,.45)}.hint-open{display:block!important;margin-top:.25rem;margin-bottom:.5rem}";
  document.head.appendChild(st);
  labels.forEach(function(l){
    if(!l||!l.parentNode)return;
    var p=l.nextElementSibling; while(p&&p.tagName!=="P")p=p.nextElementSibling;
    if(!p)return;
    var w=document.createElement("div");w.className="hint-wrap";
    l.parentNode.insertBefore(w,l);w.appendChild(l);
    var b=document.createElement("button");b.type="button";b.className="hint-btn";b.textContent="!";
    b.setAttribute("aria-label","عرض الشرح / Show hint");b.setAttribute("aria-expanded","false");
    w.appendChild(b);
    p.style.display="none";
    b.addEventListener("click",function(){var o=b.getAttribute("aria-expanded")==="true";b.setAttribute("aria-expanded",o?"false":"true");p.style.display=o?"none":"block";});
  });
})();
</script>
