#!/usr/bin/env python3
"""13 Dec 2026 (Mohamed, via main): a build is not done because its HTML exists.

An undefined helper in renderSwiftTable threw on every render and aborted the page's init before the
amount field, the bank list and the type filters were wired. Every page still looked built; the calculator
was dead for visitors. This gate drives a real browser against a built page and fails unless the controls
actually move the page: the amount field sets the calculator's amount, the bank list filters, the type
filter filters, the cards render an expected-return box, the SWIFT table fills, and the console is clean.

Runs where the tools CLI lives (it borrows a cloud browser lease), not in the repo's build box:

    python3 scripts/audit_interactive.py --url https://egyptbanks.github.io/preview/

Exit 0 when every check passes, 1 otherwise.
"""
import argparse, json, subprocess, sys, time

CHECK_JS = r"""
const wait = ms => new Promise(r => setTimeout(r, ms));
const out = { checks: {} };
for (let i = 0; i < 160; i++) { if (typeof KNOWLEDGE_BASE !== "undefined" && (KNOWLEDGE_BASE.products || []).length > 0) break; await wait(250); }
// the page loads its data asynchronously: wait until the list is built and the counter left its loading text
for (let i = 0; i < 120; i++) {
  const sel = document.getElementById("bank-select");
  const cnt = (document.querySelector("#results-counter") || {}).textContent || "";
  // the static markup already carries every bank; the built list starts with the empty title option
  if (sel && sel.options.length > 5 && sel.options[0].value === "") break;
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
"""

def cli(*args):
    p = subprocess.run(["tools", *args], capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("tools %s failed: %s" % (" ".join(args[:2]), (p.stderr or p.stdout).strip()[:400]))
    return p.stdout

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    a = ap.parse_args()
    lease = json.loads(cli("cloud_browser_scheduler", "acquire", "--task-description", "interactivity gate",
                           "--url", a.url, "--json"))["lease_id"]
    tab = None
    try:
        tabs = json.loads(cli("cloud_browser", "list-tabs", "--lease-id", lease, "--json"))
        tab = (tabs if isinstance(tabs, list) else tabs.get("tabs") or [{}])[0].get("tab_id", 1)
        time.sleep(4)
        res = json.loads(cli("cloud_browser", "execute-js", "--lease-id", lease, "--tab-id", str(tab),
                             "--script", CHECK_JS, "--json"))
        if isinstance(res, dict) and "result" in res:
            res = res["result"]
        out = json.loads(res) if isinstance(res, str) else res
        con = json.loads(cli("cloud_browser", "read-console", "--lease-id", lease, "--tab-id", str(tab), "--json"))
        errors = [m for m in (con if isinstance(con, list) else con.get("messages") or []) if m.get("level") == "error"]
    finally:
        cli("cloud_browser", "report", "--lease-id", lease, "--website", a.url.split("/")[2],
            "--outcome", "success", "--did", "found", "--json")
        cli("cloud_browser_scheduler", "release", "--lease-id", lease, "--json")

    c = out.get("checks") or {}
    fails = []
    if not out.get("cards"): fails.append("no cards rendered")
    if not c.get("amountInput"): fails.append("the amount field does not set the calculator's amount")
    if not (c.get("returnBoxes") or 0) > 0: fails.append("no card shows an expected-return box")
    if not c.get("bankFilter"): fails.append("the bank list does not filter (all=%s nbe=%s)" % (out.get("bankAll"), out.get("bankNbe")))
    if not c.get("typeFilter"): fails.append("the type filter does not filter")
    if not c.get("swiftTable"): fails.append("the SWIFT table is empty (%s chars)" % out.get("swiftLen"))
    if errors: fails.append("console errors: " + " | ".join(e.get("message", "")[:160] for e in errors[:3]))
    print(json.dumps({"url": a.url, "cards": out.get("cards"), "checks": c, "console_errors": len(errors), "fail": fails}, ensure_ascii=False, indent=1))
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
