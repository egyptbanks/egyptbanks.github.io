(function(){
  var R="/preview/d3/";
  function inside(p){return p.indexOf(R)===0||p.indexOf("/assets/")===0||p.indexOf("/data/")===0||p.indexOf("/en/")===0;}
  function fix(){
    var as=document.querySelectorAll("a[href]");
    for(var i=0;i<as.length;i++){
      var a=as[i],raw=a.getAttribute("href");
      if(!raw||raw.charAt(0)==="#"||/^(mailto:|tel:|javascript:)/i.test(raw))continue;
      var abs;try{abs=new URL(a.href,location.href);}catch(_){continue;}
      if(abs.origin!==location.origin)continue;
      var p=abs.pathname;
      if(inside(p))continue;
      a.setAttribute("href",R+p.replace(/^\//,"")+abs.search+abs.hash);
    }
  }
  document.addEventListener("click",function(e){
    var a=e.target.closest&&e.target.closest("a[href]");
    if(!a)return;
    var raw=a.getAttribute("href");
    if(!raw||raw.charAt(0)==="#"||/^(mailto:|tel:|javascript:)/i.test(raw))return;
    var abs;try{abs=new URL(a.href,location.href);}catch(_){return;}
    if(abs.origin!==location.origin)return;
    var p=abs.pathname;
    if(inside(p))return;
    e.preventDefault();
    location.href=R+p.replace(/^\//,"")+abs.search+abs.hash;
  },true);
  if(document.readyState!=="loading")fix();else document.addEventListener("DOMContentLoaded",fix);
  setTimeout(fix,700);setTimeout(fix,2000);
  var t=null;
  try{new MutationObserver(function(){if(t)return;t=setTimeout(function(){t=null;fix();},350);}).observe(document.documentElement,{childList:true,subtree:true});}catch(_){}
})();
