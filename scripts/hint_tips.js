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
</script>
