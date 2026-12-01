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
  st.textContent=".rb-box{position:relative}.rb-info{position:absolute;top:.5rem;right:.5rem;width:1.3rem;height:1.3rem;border-radius:9999px;border:1.5px solid #D1D5DB;background:#fff;color:#9CA3AF;font-weight:800;font-size:.8rem;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;box-shadow:none}html.lang-en .rb-info{right:auto;left:.5rem}.rb-info[aria-expanded=true]{border-color:#9CA3AF;color:#6B7280}.rb-box>span:first-of-type{padding-right:1.8rem}html.lang-en .rb-box>span:first-of-type{padding-right:0;padding-left:1.8rem}.rb-bubble{position:absolute;top:calc(100% + 6px);right:.5rem;z-index:50;max-width:88%;width:max-content;background:#fff;color:#6B7280;border:1px solid #D1D5DB;border-radius:.75rem;padding:.5rem .7rem;font-size:.75rem;font-weight:400;line-height:1.5;text-align:start;pointer-events:none}html.lang-en .rb-bubble{right:auto;left:.5rem}";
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
</script>
