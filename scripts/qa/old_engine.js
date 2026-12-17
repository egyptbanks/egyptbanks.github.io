/* old_engine.js - نسخة المحرك القديم (مطابق الكلمات المفتاحية) كما كانت داخل index.html
   قبل إعادة البناء في 18 ديسمبر 2026. تُستخدم فقط لقياس نسبة الإجابة قبل/بعد.
   استُخرجت آليًا من الكتلة qa-widget بلا أي تعديل على منطقها. */
module.exports = function makeOldEngine(env) {
  env = env || {};
  var KNOWLEDGE_BASE = env.kb || globalThis.KNOWLEDGE_BASE;
  var rankRate = env.rankRate || globalThis.rankRate;
  var rankBasisText = env.rankBasisText || globalThis.rankBasisText;
function esc(s){ return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
  function norm(s){
    return String(s||"").replace(/[\u064B-\u0652\u0640]/g,"")
      .replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/ؤ/g,"و").replace(/ئ/g,"ي")
      .replace(/ة/g,"ه").replace(/[^\u0621-\u064Aa-zA-Z0-9%\.\s]/g," ").replace(/\s+/g," ").trim().toLowerCase();
  }
  function kb(){ try { if (typeof KNOWLEDGE_BASE !== "undefined" && KNOWLEDGE_BASE && KNOWLEDGE_BASE.products) return KNOWLEDGE_BASE; } catch(e) {} return null; }
  function bankName(id){ var k=kb(); return (k && k.banks && k.banks[id] && k.banks[id].nameAr) ? k.banks[id].nameAr : id; }
  function plink(p){ return "banks/" + String(p.bankId||"").toLowerCase() + "/" + p.id + "/"; }
  function catOf(n){
    if(/شهاد|شهايد|شهاده/.test(n)) return "certificates";
    if(/حساب|حسابات/.test(n)) return "accounts";
    if(/وديع|ودايع|وديعه/.test(n)) return "deposits";
    return null;
  }
  var CAT_AR={certificates:"شهادات",accounts:"حسابات",deposits:"ودائع"};
  function termOf(n){
    var m=n.match(/(\d+)\s*(سنوات|سنه|سنين)/); if(m) return {years:+m[1], raw:m[1]+" سنوات"};
    var w={"ثلاث":3,"سنتين":2,"خمس":5,"سبع":7,"عشر":10,"سنه":1,"سنة":1};
    for(var k in w){ if(new RegExp("(^|\\s)"+k+"(\\s|$)").test(n)) return {years:w[k], raw:k}; }
    var mo=n.match(/(\d+)\s*شهر/); if(mo) return {months:+mo[1], raw:mo[1]+" شهر"};
    return null;
  }
  function hasTerm(p, t){
    if(!t) return true;
    var d=norm((p.duration||"")+" "+(p.subtitle||""));
    if(t.years){ if(new RegExp("(^|\\D)"+t.years+"\\s*سن").test(d)) return true; if(t.years===2&&/سنتين/.test(d)) return true; return false; }
    if(t.months){ return new RegExp(t.months+"\\s*شهر").test(d); }
    return true;
  }
  function rankRateSafe(p){
    try { if (typeof rankRate === "function") { var r = rankRate(p); if (Number.isFinite(r)) return r; } } catch(e) {}
    return Number(p.headlineRate) || 0;
  }
  function basisText(p){ try { if (typeof rankBasisText === "function") return rankBasisText(p); } catch(e) {} return ""; }
  function rank(list){ return list.slice().sort(function(a,b){ return rankRateSafe(b) - rankRateSafe(a); }); }
  function line(p){
    var rate = p.rateDisplay || (p.headlineRate!=null ? p.headlineRate+"%" : "غير متاح في المصدر");
    return "• <b>"+esc(p.name)+"</b> — "+esc(bankName(p.bankId))+"\n   العائد: "+esc(rate)+"\n   "+esc(basisText(p))+"\n   <a href=\""+esc(plink(p))+"\">صفحة المنتج</a> · <a href=\""+esc(p.sourceUrl||"#")+"\" target=\"_blank\" rel=\"noopener\">المصدر الرسمي</a>";
  }
  function findProduct(n){
    var k=kb(); if(!k) return null;
    var toks=n.split(" ").filter(function(w){ return w.length>=3 && !/^(منتج|منتجات|عايز|ايه|ايش|كام|الذي|اللي|في|عن|علي|من|هل|شروط|تفاصيل|بيانات)$/.test(w); });
    var best=null, bestScore=0;
    (k.products||[]).forEach(function(p){
      var name=norm(p.name), score=0;
      toks.forEach(function(t){ if(name.indexOf(t)>=0) score+=1; });
      if(score>bestScore){ bestScore=score; best=p; }
    });
    return bestScore>=2 ? best : null;
  }
  function answer(q){
    var n=norm(q), k=kb();
    if(!k) return "<span class='qa-na'>غير متاح في المصدر</span> — لم يتم تحميل بيانات الموقع بعد. يرجى المحاولة بعد قليل.";
    if(/^(سلام|اهلا|هاي|مرحبا)/.test(n)) return "أهلاً. اسأل عن أي شهادة أو حساب أو وديعة في الموقع، أو عن أعلى عائد في فئة معينة.";
    var cat=catOf(n), term=termOf(n), wantsRank=/اعلي|افضل|اقوي|اكبر|اقصي|مين/.test(n);
    if(wantsRank && (cat||term)){
      var list=(k.products||[]).filter(function(p){ return (!cat||p.category===cat) && !p.discontinued && !p.unverified && hasTerm(p,term); });
      if(!list.length) return "<span class='qa-na'>غير متاح في المصدر</span> — لا توجد في بيانات الموقع "+(cat?CAT_AR[cat]:"منتجات")+(term?" بمدة "+esc(term.raw):"")+".";
      var top=rank(list).slice(0,3);
      return "أعلى "+(cat?CAT_AR[cat]:"منتجات")+(term?" "+esc(term.raw):"")+" في بيانات الموقع:\n"+top.map(line).join("\n");
    }
    var p=findProduct(n);
    if(p){
      return "<b>"+esc(p.name)+"</b> — "+esc(bankName(p.bankId))+"\n"+
        "العائد: "+esc(p.rateDisplay || (p.headlineRate!=null?p.headlineRate+"%":"غير متاح"))+"\n"+
        "المدة: "+esc(p.duration||"غير متاح في المصدر")+"\n"+
        "دورية الصرف: "+esc(p.payout||"غير متاح في المصدر")+"\n"+
        "الحد الأدنى: "+esc(p.minAmount||"غير متاح في المصدر")+"\n"+
        (p.notes&&p.notes.length?("ملاحظات: "+esc(p.notes.join(" — "))+"\n"):"")+
        "<a href=\""+esc(plink(p))+"\">صفحة المنتج</a> · <a href=\""+esc(p.sourceUrl||"#")+"\" target=\"_blank\" rel=\"noopener\">المصدر الرسمي</a>";
    }
    if((cat||term) && (wantsRank || n.split(" ").length <= 2)){
      var list2=(k.products||[]).filter(function(x){ return (!cat||x.category===cat) && !x.discontinued && !x.unverified && hasTerm(x,term); });
      if(list2.length) return "أعلى "+(cat?CAT_AR[cat]:"منتجات")+(term?" "+esc(term.raw):"")+" في بيانات الموقع:\n"+rank(list2).slice(0,3).map(line).join("\n");
    }
    return "<span class='qa-na'>غير متاح في المصدر</span> — لا توجد نتائج مطابقة لسؤالك في بيانات الموقع. يرجى تجربة اسم منتج أو بنك.";
  }
  
  return answer;
};
