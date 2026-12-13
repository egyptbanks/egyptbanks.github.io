const wait = ms => new Promise(r => setTimeout(r, ms));
const out = { checks: {} };
for (let i = 0; i < 160; i++) { if (typeof KNOWLEDGE_BASE !== "undefined" && (KNOWLEDGE_BASE.products || []).length > 0) break; await wait(250); }
// the page loads its data asynchronously: wait until the list is built and the counter left its loading text
for (let i = 0; i < 120; i++) {
  const sel = document.getElementById("bank-select");
  const cnt = (document.querySelector("#results-counter") || {}).textContent || "";
  if (sel && sel.options.length > 5 && !/تحميل|Loading/i.test(cnt)) break;
  await wait(250);
}
await wait(400);
// pristine: no bank chosen - the walkthrough box holds the area, no cards, no counter
out.pristine = {
  bank: state.selectedBank,
  selectValue: (document.getElementById("bank-select") || {}).value,
  cards: document.querySelectorAll("#products-grid article").length,
  emptyVisible: !document.getElementById("products-empty").classList.contains("hidden")
};
out.checks.pristine = out.pristine.bank === "ALL" && out.pristine.selectValue === "" && out.pristine.cards === 0 && out.pristine.emptyVisible;
// choose a bank, then everything must work
const bs = document.getElementById("bank-select");
bs.value = "NBE"; bs.dispatchEvent(new Event("change", { bubbles: true }));
await wait(900);
out.afterBank = { cards: document.querySelectorAll("#products-grid article").length, counter: (document.querySelector("#results-counter") || {}).textContent.trim().slice(0, 40) };
out.checks.bankChosen = out.afterBank.cards > 0;
const el = document.getElementById("amount-input");
el.value = "1000000"; el.dispatchEvent(new Event("input", { bubbles: true }));
await wait(800);
out.checks.amountInput = state.amount === 1000000;
out.checks.returnBoxes = document.querySelectorAll("#products-grid [data-er]").length;
const btn = document.querySelector('.filter-type-btn[data-type="certificates"]');
if (btn) { btn.click(); await wait(700); }
out.checks.typeFilter = !!btn && state.selectedType === "certificates";
out.swiftLen = (document.getElementById("swift-table-body") || { innerHTML: "" }).innerHTML.length;
out.checks.swiftTable = out.swiftLen > 1000;
return JSON.stringify(out);
