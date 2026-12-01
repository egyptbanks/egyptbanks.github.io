<script>
/* 1 Dec: step hints (1-5 in the planner) are folded behind a gold "!" button next to each heading */
(function(){
  var labels=[document.getElementById("cur-title"),document.querySelector('label[for="amount-input"]')];
  document.querySelectorAll("#plan-section label").forEach(function(l){var t=l.textContent.trim();if(/^[34]\./.test(t))labels.push(l)});
  labels.push(document.querySelector('label[for="bank-select"]'));
  var st=document.createElement("style");
  st.textContent=".hint-wrap{display:flex;align-items:center;gap:.4rem}.hint-btn{flex:none;width:1.25rem;height:1.25rem;border-radius:9999px;border:1.5px solid #C59B27;background:#FFF8E1;color:#B8860B;font-weight:900;font-size:.8rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;font-family:inherit}.hint-btn[aria-expanded=true]{background:#C59B27;color:#fff}.hint-open{display:block!important;margin-top:.25rem;margin-bottom:.5rem}";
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
