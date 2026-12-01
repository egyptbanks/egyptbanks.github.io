<script>
/* 1 Dec: step hints (1-5 in the planner) are folded behind a gold "!" button next to each heading */
(function(){
  var labels=[document.getElementById("cur-title"),document.querySelector('label[for="amount-input"]')];
  document.querySelectorAll("#plan-section label").forEach(function(l){var t=l.textContent.trim();if(/^[34]\./.test(t))labels.push(l)});
  labels.push(document.querySelector('label[for="bank-select"]'));
  var st=document.createElement("style");
  st.textContent=".hint-wrap{display:flex;align-items:center;gap:.4rem;position:relative}.hint-first{margin-bottom:.5rem}.hint-btn{flex:none;width:1.4rem;height:1.4rem;border-radius:9999px;border:0;background:linear-gradient(145deg,#F6D365,#D4A017);color:#4A3200;font-weight:800;font-size:.85rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;font-family:inherit;box-shadow:0 1px 3px rgba(150,110,0,.45),inset 0 1px 0 rgba(255,255,255,.55)}.hint-btn[aria-expanded=true]{box-shadow:0 0 0 3px rgba(212,160,23,.35),0 1px 3px rgba(150,110,0,.45)}.hint-bubble{position:absolute;top:calc(100% + 8px);inset-inline-start:0;z-index:50;max-width:min(19rem,86vw);width:max-content;background:#FFFBEB;color:#3B2A00;border:1px solid #E3BE55;border-radius:.75rem;padding:.55rem .75rem;font-size:.8rem;font-weight:500;line-height:1.5;box-shadow:0 6px 18px rgba(80,60,0,.22);pointer-events:none}.hint-bubble:before{content:\"\";position:absolute;top:-6px;inset-inline-start:1.6rem;width:10px;height:10px;background:#FFFBEB;border-top:1px solid #E3BE55;border-left:1px solid #E3BE55;transform:rotate(45deg)}[dir=rtl] .hint-bubble:before{border-left:0;border-right:1px solid #E3BE55;border-top:1px solid #E3BE55}";
  document.head.appendChild(st);
  labels.forEach(function(l){
    if(!l||!l.parentNode)return;
    var p=l.nextElementSibling; while(p&&p.tagName!=="P")p=p.nextElementSibling;
    if(!p)return;
    var w=document.createElement("div");w.className="hint-wrap"+(l.id==="cur-title"?" hint-first":"");
    l.parentNode.insertBefore(w,l);w.appendChild(l);
    var b=document.createElement("button");b.type="button";b.className="hint-btn";b.textContent="!";
    b.setAttribute("aria-label","عرض الشرح / Show hint");b.setAttribute("aria-expanded","false");
    w.appendChild(b);
    p.style.display="none";
    var bub=document.createElement("div");bub.className="hint-bubble";bub.setAttribute("role","tooltip");bub.hidden=true;w.appendChild(bub);
    function close(){b.setAttribute("aria-expanded","false");bub.hidden=true}
    b.addEventListener("click",function(e){e.stopPropagation();var o=b.getAttribute("aria-expanded")==="true";
      document.querySelectorAll(".hint-btn[aria-expanded=true]").forEach(function(x){x.click()});
      if(o){close();return}
      bub.textContent=p.textContent.trim();b.setAttribute("aria-expanded","true");bub.hidden=false;});
    document.addEventListener("click",close);
  });
})();
</script>
