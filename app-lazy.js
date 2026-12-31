/* app-lazy.js - the part of the page script that is not needed to paint: the product cards, the
   calculator, the funds sections and the FX/SWIFT tables. Loaded from app.js after load (idle) or at the
   first interaction, and only once. The functions below are the same ones that used to sit in app.js; they
   read the same globals, so nothing else in the page had to change.
   22 Dec 2026 (Mohamed, via main): split out of app.js so the first paint no longer waits for it. */
(function () {
        function renderProducts() {
            if (RENDER_WAITING) { clearTimeout(RENDER_TIMER); RENDER_WAITING = false; }
            const grid = document.getElementById("products-grid");
            // 19 Dec 2026 (via main): a filter chosen before the data arrives keeps its loading line and is
            // drawn the moment the files land (the boot calls renderProducts again). The guard waits for the
            // whole merge, not the first non-empty list: drawing on the knowledge-base file alone would show
            // a count that is briefly wrong (21 instead of 53), and a number that changes on screen is a bug.
            if (!window.__kbLoaded) {
                PAINT_TOKEN++;
                if (PAINT_IO) { try { window.removeEventListener("scroll", PAINT_IO); } catch (e) {} PAINT_IO = null; }
                grid.classList.remove("hidden");
                grid.innerHTML = '<div class="col-span-full text-center text-sm font-semibold text-gray-500 py-10">جارٍ تحميل الأوعية الادخارية...</div>';
                const _pe = document.getElementById("products-empty"); if (_pe) _pe.classList.add("hidden");
                return;
            }
            // 19 Dec 2026 (via main): a bank chosen before its slice landed keeps the same honest loading line -
            // never «لا توجد نتائج مطابقة» and never an empty grid - and the slice is asked for once.
            const _sb = state.selectedBank;
            if (_sb && _sb !== "ALL" && !EGP_FULL_LOADED && !EGP_SLICES[_sb]) {
                ensureBankSlice(_sb);
                PAINT_TOKEN++;
                if (PAINT_IO) { try { window.removeEventListener("scroll", PAINT_IO); } catch (e) {} PAINT_IO = null; }
                grid.classList.remove("hidden");
                grid.innerHTML = '<div class="col-span-full text-center text-sm font-semibold text-gray-500 py-10">جارٍ تحميل الأوعية الادخارية...</div>';
                const _pe2 = document.getElementById("products-empty"); if (_pe2) _pe2.classList.add("hidden");
                return;
            }
            const productsSection = document.getElementById("products-section");
            const fundsSection = document.getElementById("funds-section");
            const counterEl = document.getElementById("results-counter");

            // 7 Dec 2026 (Mohamed): the funds section follows the bank selector exactly like the products grid.
            const bankFunds = (KNOWLEDGE_BASE.funds || []).filter(f =>
                (state.selectedBank === "ALL" || f.bankId === state.selectedBank) &&
                (state.selectedMode !== "islamic" || f.islamic));
            // 7 Dec 2026 (Mohamed): the section also carries the other-banks fund table, so a bank with only
            // those rows still counts as having funds.
            const bankOtherFunds = (((KNOWLEDGE_BASE.otherFunds || {}).rows) || []).filter(r =>
                (state.selectedBank === "ALL" || r.bankId === state.selectedBank) &&
                (state.selectedMode !== "islamic" || r.islamic));
            const bankFundCount = bankFunds.length + bankOtherFunds.length;

            syncModeUI();
            TERM_STAT.unk = 0;
            // 7 Dec 2026 (Mohamed): until a bank is chosen nothing shows in this area except the walkthrough
            // box — the product cards and the investment-funds section both wait for a bank.
            if (pePristine()) {
                productsSection.classList.remove("hidden");
                grid.innerHTML = "";
                grid.classList.add("hidden");
                fundsSection.classList.add("hidden");
                const peHead = document.getElementById("products-head");
                if (peHead) peHead.classList.add("hidden");
                const pe = document.getElementById("products-empty");
                if (pe) {
                    pe.classList.remove("hidden"); pe.classList.add("pe-box");
                    // build once, so a redraw does not restart the explainer
                    if (!pe.getAttribute("data-built")) { pe.innerHTML = productsEmptyHtml(); pe.setAttribute("data-built", "1"); if (typeof peMountVideo === "function") peMountVideo();
                        // 15 Dec 2026 (Mohamed): the box can be built after the language already switched, so the
                        // labels are re-synced once here as well; the swap alone left the English page with the Arabic alt.
                        if (isEN() && typeof peLangSwap === "function") peLangSwap(); }
                    else if (typeof peBoxSync === "function") peBoxSync();
                }
                if (typeof cbRender === "function") cbRender();
                return;
            }

            if (state.selectedType === "funds") {
                productsSection.classList.add("hidden");
                fundsSection.classList.remove("hidden");
                counterEl.textContent = isEN()
                    ? (bankFundCount === 0 ? "No investment funds" : `Showing investment funds (${fundCountText(bankFundCount, true)})`)
                    : (bankFundCount === 0 ? "لا توجد صناديق" : `عرض صناديق الاستثمار (${fundCountText(bankFundCount, false)})`);
                // 7 Dec 2026: the funds-type branch used to return before redrawing the two fund blocks, so a
                // bank change from a chip left the previous bank's cards under a filtered counter.
                if (typeof renderFunds === "function") renderFunds();
                if (typeof renderOtherFunds === "function") renderOtherFunds();
                if (typeof cbRender === "function") cbRender();
                return;
            } else {
                productsSection.classList.remove("hidden");
                if (state.selectedType === "all" && bankFundCount > 0) {
                    fundsSection.classList.remove("hidden");
                } else {
                    fundsSection.classList.add("hidden");
                }
                // 9 Dec 2026 (Mohamed): with type=all the fund blocks stay on screen, so a bank change has to
                // redraw them too — they used to keep the previous bank's cards under a filtered counter.
                if (typeof renderFunds === "function") renderFunds();
                if (typeof renderOtherFunds === "function") renderOtherFunds();
            }
            grid.classList.remove("hidden");
            const peHead2 = document.getElementById("products-head");
            if (peHead2) peHead2.classList.remove("hidden");
            if (typeof peClear === "function") peClear();
            let filtered = KNOWLEDGE_BASE.products.filter(item => {
                const matchMode = state.selectedMode === "all" || (state.selectedMode === "islamic") === !!item.islamic;
                const matchBank = matchMode && (state.selectedBank === "ALL" || item.bankId === state.selectedBank);
                // 7 Dec 2026 (Mohamed): the cards keep the live behaviour — the product-type chip still
                // filters them once a bank is chosen. The type chip also drives the summary card.
                const matchType = state.selectedType === "all" || item.category === state.selectedType;
                const matchRate = state.selectedRate === "all" || item.rateType === state.selectedRate;
                // 1 Jan 2027 (Mohamed, via main): the currency chosen in the calculator has to filter the cards, not
                // just the money in them. With the Egyptian pound selected, a dollar certificate was sitting under a
                // pound account and its box read 4,950 dollars. A card that is priced in another currency belongs in
                // that currency's list only - it is indexed there by ebIndexCurrencies, so nothing goes missing.
                const matchCur = prodCur(item) === state_currency;
                return matchBank && matchType && matchRate && matchCur && termOk(item);
            });

            // 21 Dec 2026 (item 6): the duplicate filter runs before the count and the top card, so the
            // counter, the ranking and the grid all agree on the same set.
            filtered = curDupFilter(filtered);
            filtered.sort(rankCompare); termNote(filtered);

            const topItem = filtered.find(it => {
                if (!state.amount) return true;
                const m = productMinimum(it);
                return !(m !== null && state.amount < m);
            });
            const maxRate = topItem ? rankRateAt(topItem) : null;
            // 21 Dec 2026 (Mohamed, via main): with no amount typed the order is the top published tier, and the
            // counter says so instead of leaving the reader to assume it follows their amount.
            counterEl.textContent = `الأوعية المطابقة: ${filtered.length}` + (state.amount ? "" : " · الترتيب بأعلى شريحة");
            updateCompareLine();
            // 15 Dec 2026 (Mohamed): the counts are only exact once the data is in, so the explainer sentence follows them
            if (typeof peSyncLabels === "function") peSyncLabels();
            // 19 Dec 2026 (via main): the calculator ranks across every bank, so it waits for the whole file
            // rather than ranking inside one bank's slice and then changing its answer.
            if (typeof cbRender === "function" && egpRankingReady()) cbRender();

            if (filtered.length === 0) {
                // 13 Dec 2026: a paint that was already chunking would keep appending cards under this
                // message, so the empty state and stale cards showed together. Bumping the token stops it.
                PAINT_TOKEN++;
                if (PAINT_IO) { try { window.removeEventListener("scroll", PAINT_IO); } catch (e) {} PAINT_IO = null; }
                grid.innerHTML = `
                    <div class="col-span-full bg-white rounded-2xl border border-gray-200 p-8 text-center">
                        <p class="text-base font-extrabold text-gray-800">لا توجد نتائج مطابقة</p>
                        <p class="text-xs text-gray-500 mt-1">يرجى تعديل معايير البحث: المدة أو نوع الوعاء أو البنك.</p>${TERM_M ? `<p class="text-xs font-extrabold text-gray-700 mt-3">لا توجد مدة مطابقة تماماً. المدد المتاحة مع اختياراتك الحالية:</p><div class="flex flex-wrap justify-center gap-2 mt-2">${termAvail().map(c => `<button type="button" onclick="termSet(${c[0]})" class="term-btn bg-gray-50 text-gray-700 font-bold text-xs py-2 px-3 rounded-xl border border-gray-200">${c[1]}</button>`).join("") || "<span class=\"text-xs text-gray-500\">-</span>"}</div>` : ""}
                    </div>
                `;
                return;
            }

            paintGrid(grid, filtered, maxRate);
        }

        // 7 Dec 2026 (Mohamed): painting 553 cards in one go froze the page for ~1.6 s on a phone,
        // so every keystroke waited behind the previous repaint. Cards are now appended in small
        // chunks, which keeps the main thread free between slices (typing never waits for the list).
        // 7 Dec 2026 (Mohamed): the whole list is ~3.8 MB of HTML (553 cards), and building + parsing it
        // blocked the phone for ~2.4 s on every keystroke pause. Only the first screenful is built now;
        // the rest loads in pages as he scrolls, so a repaint costs a fraction of that.
        // 18 Dec 2026 (via main): a 24-card slice cost about 300 ms of main-thread time on a throttled phone,
        // so scrolling the list was a chain of 300 ms freezes. Slices are now 6 cards, built only when a
        // sentinel near the end of the list comes into view and only between frames, so no single task
        // carries a whole page. Same markup, same order, same totals.
        // 22 Dec 2026 (Mezo, via main): «عرض المزيد» painted six cards a click, so a 404-result list needed 67
        // clicks - the list was reachable in theory and unusable in practice. A click now paints a readable
        // slice; the scroll sentinel keeps painting small chunks for a reader who just scrolls.
        const PAINT_PAGE = 6;
        const PAINT_CLICK = 60;
        // 19 Dec 2026 (via main): the expected-return figure is forced onto one line so every card keeps the
        // same height, and on a narrow desktop card the longest at-maturity line («≈ 257,322 دولار إجماليًا على
        // 12 شهور») ran past the box and lost its last word. The figure now shrinks its own font, only as far as
        // it must, until the whole line fits. Nothing about the wording changes; the size is per card.
        function fitErFigure(f) {
            if (!f) return;
            f.style.fontSize = "";
            let fs = parseFloat(window.getComputedStyle(f).fontSize) || 16;
            let n = 0;
            while (f.scrollWidth > f.clientWidth + 1 && fs > 11 && n++ < 14) {
                fs -= 0.5;
                f.style.fontSize = fs.toFixed(2) + "px";
            }
        }
        // 19 Dec 2026 (Mohamed, 8:59pm): the rate line carries the rate only - never "(اعتباراً من …)". The published
        // effective date lives in the card's own notes, once; a product whose page publishes no effective date says
        // «غير مؤرخ» in the same place. This runs on the painted card, so it covers every rate path (headline, tier,
        // frequency line) without touching the data.
        function dedupeEffNotes(root, from) {
            const cards = root && root.children ? Array.prototype.slice.call(root.children, from || 0) : [];
            const RX = /\s*\(?\s*اعتبارا[ً]?\s*من\s+(?:\d{1,2}\s+[^)\d]{2,20}\d{4}|\d{1,2}\/\d{1,2}\/\d{4})\s*\)?/g;
            for (let i = 0; i < cards.length; i++) {
                const c = cards[i];
                if (!c.querySelector) continue;
                // 19 Dec 2026 (Mohamed): a note that repeats the card's own review date in brackets prints the same
                // date twice; the footer already carries it, so the bracketed copy goes.
                try {
                    const _rv = ((c.textContent || "").match(/مراجعة:\s*([^\n]{4,32}?)\s*(?:المصدر|$)/) || [])[1];
                    if (_rv) {
                        const _d = _rv.trim();
                        const _re = new RegExp("\\s*\\(\\s*" + _d.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\s*\\)");
                        c.querySelectorAll("ul.list-disc li").forEach(function (li) {
                            if (_re.test(li.innerHTML)) li.innerHTML = li.innerHTML.replace(_re, "");
                        });
                    }
                } catch (e) {}
                let effDate = "";
                const tw = document.createTreeWalker(c, NodeFilter.SHOW_TEXT, { acceptNode: function (n) {
                    return (n.parentElement && n.parentElement.closest && n.parentElement.closest("ul.list-disc")) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
                } });
                const hits = [];
                let node;
                while ((node = tw.nextNode())) {
                    if (/اعتبارا[ً]?\s*من/.test(node.nodeValue || "")) hits.push(node);
                }
                hits.forEach(function (n) {
                    const t = n.nodeValue || "";
                    const m = t.match(/(\d{1,2}\s+\S+\s+\d{4}|\d{1,2}\/\d{1,2}\/\d{4})/);
                    if (m && !effDate) effDate = m[1];
                    n.nodeValue = t.replace(RX, " ").replace(/\s{2,}/g, " ").replace(/\s+([).،])/g, "$1").replace(/\(\s*\)/g, "").trim();
                });
                const ul = c.querySelector("ul.list-disc");
                if (ul) {
                    const items = Array.prototype.slice.call(ul.querySelectorAll("li"));
                    const saidDate = items.some(function (li) { return /تسري|سريان|اعتباراً من|اعتبارا من|effective from/i.test(li.textContent || ""); });
                    if (effDate && !saidDate) {
                        const li = document.createElement("li");
                        li.innerHTML = '<span data-eff="1">' + (isEN() ? "Prices effective from " : "تسري الأسعار اعتباراً من ") + effDate + "</span>";
                        ul.insertBefore(li, ul.firstChild);
                        Array.prototype.slice.call(ul.querySelectorAll("[data-na]")).forEach(function (na) {
                            const pli = na.closest ? na.closest("li") : na.parentNode;
                            (pli || na).parentNode.removeChild(pli || na);
                        });
                    } else if (saidDate) {
                        items.forEach(function (li) { const na = li.querySelector("[data-na]"); if (na) li.parentNode.removeChild(li); });
                    }
                    if (!ul.querySelector("li")) ul.parentNode.removeChild(ul);
                }
            }
        }
        function fitErFigures(root, from) {
            if (!root) return;
            const cards = root.children ? Array.prototype.slice.call(root.children, from || 0) : [root];
            for (let c = 0; c < cards.length; c++) {
                const f = cards[c].querySelector ? cards[c].querySelector("[data-er] .er-f") : null;
                if (f) fitErFigure(f);
            }
        }
        window.addEventListener("resize", function () {
            clearTimeout(window.__fitErT);
            window.__fitErT = setTimeout(function () { fitErFigures(document.getElementById("products-grid"), 0); }, 150);
        });
        // 21 Dec 2026 (Mohamed, via main - item 6): one product, one card. Each id below is a general card that
        // covers several currencies and already has a dedicated card of that currency from the same source
        // page (abc-td-regular vs usd-abc-td on bank-abc.com/.../time-deposits, dep-aaib-short-term vs
        // usd-aaib-short-deposit on aaib.com/deposits/short-term-deposit). It hides in that currency view only;
        // the general view keeps it and nothing is deleted from the data. Keyed by source page, not by name.
        const CUR_DUP_HIDE = { "usd": ["abc-td-regular", "dep-aaib-short-term"] };
        function curDupFilter(list) {
            const hide = CUR_DUP_HIDE[state_currency];
            if (!hide || !list || !list.length) return list;
            return list.filter(p => hide.indexOf(p.id) < 0);
        }
        // 23 Dec 2026 (Mohamed, via main): rebuilding the whole grid for one card's change cost ~2 s per tap.
        // This rebuilds that one card from the same HTML the list uses and keeps it where it was on screen.
        function repaintCard(id) {
            const el = document.getElementById("card-" + id);
            const item = window.__paintedItems ? window.__paintedItems.get(id) : null;
            if (!el || !item) return false;
            let html = "";
            try { html = productCardHtml(item, window.__paintMaxRate); } catch (e) { return false; }
            const tmp = document.createElement("div");
            tmp.innerHTML = html;
            const node = tmp.firstElementChild;
            if (!node) return false;
            const top0 = el.getBoundingClientRect().top;
            el.replaceWith(node);
            const top1 = node.getBoundingClientRect().top;
            if (Math.abs(top1 - top0) > 1) window.scrollBy(0, top1 - top0);
            const parent = node.parentNode;
            if (parent) {
                const idx = [...parent.children].indexOf(node);
                try { fitErFigures(parent, idx); } catch (e) {}
                try { dedupeEffNotes(parent, idx); } catch (e) {}
            }
            return true;
        }
        window.repaintCard = repaintCard;

        function paintGrid(grid, list, maxRate) {
            list = curDupFilter(list);
            // 22 Dec 2026 (Mohamed, via main): the full data file lands after the first slice, and that repaint
            // used to throw away every card the visitor had opened. The count now carries over that one repaint;
            // a filter change resets it, so 6 cards is still the start of every new list.
            window.__keepPaint = false;   // the count is reset by the filter handlers, never by a repaint
            const tok = ++PAINT_TOKEN;
            // 22 Dec 2026 (Mezo, via main): the token lives on the grid this paint owns. An unrelated renderer
            // that bumps PAINT_TOKEN (the funds strip, the empty state) used to kill the «عرض المزيد» button
            // permanently, because every later click found a stale token and returned.
            grid.__paintTok = tok;
            if (PAINT_IO) { try { window.removeEventListener("scroll", PAINT_IO); } catch (e) {} PAINT_IO = null; }
            grid.innerHTML = "";
            let i = 0;
            const more = document.createElement("div");
            more.className = "col-span-full flex justify-center py-3";
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "cb-more";
            more.appendChild(btn);
            const addChunk = (n, showNew) => {
                if (grid.__paintTok !== tok) return;
                const end = Math.min(list.length, i + n);
                let html = "";
                for (; i < end; i++) html += productCardHtml(list[i], maxRate);
                const tmp = document.createElement("div");
                tmp.innerHTML = html;
                const frag = document.createDocumentFragment();
                while (tmp.firstChild) frag.appendChild(tmp.firstChild);
                const _before = grid.children.length;
                grid.appendChild(frag);
                // 23 Dec 2026 (Mohamed, via main): a tap inside a card repainted the whole list (~2 s on a phone).
                // The painted list is remembered so one card can be rebuilt in place instead.
                if (!window.__paintedItems) window.__paintedItems = new Map();
                for (let k = _before; k < end; k++) if (list[k]) window.__paintedItems.set(list[k].id, list[k]);
                window.__paintMaxRate = maxRate;
                fitErFigures(grid, _before);
                dedupeEffNotes(grid, _before);
                PAINT_SHOWN = i;
                if (i < list.length) {
                    btn.textContent = `عرض المزيد (${list.length - i})`;
                    // 22 Dec 2026 (Mohamed, via main): the button was only appended when it had no parent, so
                    // after the first slice it stayed in the middle of the grid and every later card landed
                    // below it. It belongs at the end of the list, always.
                    grid.appendChild(more);
                } else if (more.parentNode) more.remove();
                // 22 Dec 2026 (Mohamed, via main): a click added cards below the fold and the page did not move,
                // so the visitor saw nothing happen. The first new card is brought into view.
                if (showNew) {
                    const first = grid.children[_before];
                    if (first && first.getBoundingClientRect) {
                        const r = first.getBoundingClientRect();
                        if (r.top > 0 || r.bottom < 0) window.scrollBy(0, r.top - 80);
                    }
                }
            };
            let queued = false, io = null;
            function stopAuto() { queued = false; if (io) { try { io.disconnect(); } catch (e) {} io = null; } PAINT_IO = null; }
            function schedule() {
                if (queued) return; queued = true;
                const run = function () {
                    queued = false;
                    if (grid.__paintTok !== tok) { stopAuto(); return; }
                    if (i >= list.length) { stopAuto(); return; }
                    addChunk(PAINT_PAGE);
                };
                if (window.requestIdleCallback) requestIdleCallback(run, { timeout: 250 });
                else setTimeout(run, 16);
            }
            // 22 Dec 2026 (Mezo, via main): «عرض المزيد» died at 180 of 404 because a click only queued a
            // requestIdleCallback and every later click was swallowed while that queue flag stayed set. A click
            // now paints the next slice itself, and the button's count is the remainder after it.
            btn.addEventListener("click", () => { stopAuto(); addChunk(PAINT_CLICK, true); });
            addChunk(Math.max(PAINT_PAGE, PAINT_SHOWN || 0));
            // the next slice builds itself when the sentinel near the end of the list comes into view;
            // the button stays as a fallback for a browser without IntersectionObserver
            PAINT_IO = stopAuto;
            if (i < list.length) {
                if ("IntersectionObserver" in window) {
                    io = new IntersectionObserver(function (ents) {
                        for (let k = 0; k < ents.length; k++) { if (ents[k].isIntersecting) { schedule(); break; } }
                    }, { rootMargin: "900px 0px" });
                    io.observe(more);
                } else { schedule(); }
            }
        }

        // 17 Dec 2026 (Mohamed): the customer segment the bank itself uses for the product (أفراد / أشخاص اعتبارية /
        // شركات / هيئات), shown as one more bullet in the card's own details list, in the same style the cards already
        // use for «للأفراد فقط». The bank's word decides the wording: «فقط» only where the bank itself restricts it.
        // No segment word on the bank's page means no bullet - never a guess.
        const SEG_BULLET = { "أفراد": ["للأفراد", "For individuals"], "شركات": ["للشركات", "For companies"],
                             "هيئات": ["للهيئات", "For institutions"], "أشخاص اعتبارية": ["للأشخاص الاعتبارية", "For legal entities"] };
        function segBullet(item) {
            const w = SEG_BULLET[item.segment]; if (!w) return null;
            const only = item.segmentOnly ? (isEN() ? " only" : " فقط") : "";
            return isEN() ? w[1] + only : w[0] + only;
        }
        // 22 Dec 2026 (Mohamed, via main): one place that answers "which bank is this", never throwing. A
        // product or fund whose bank is missing from the map falls back to its own id instead of killing the
        // render - a missing name is a small blemish, an exception is a dead list.
        function bankOf(id) {
            const b = (KNOWLEDGE_BASE.banks || {})[id];
            if (b) return b;
            return { id: id, nameAr: id, nameEn: id, logoUrl: "", fallbackInitials: String(id || "").slice(0, 3), color: "#262A30" };
        }
        window.bankOf = bankOf;
        function productCardHtml(item, maxRate) {
                // 22 Dec 2026 (Mohamed, via main): a card must never depend on the bank map being complete. One
                // product (egbank-current) had no bank entry, `bank.nameAr` threw, and the whole «عرض المزيد»
                // slice died with it - the list stopped at 6 of 526. A missing bank now falls back to its id.
                const bank = bankOf(item.bankId);
                const minReq = productMinimum(item);
                const isBelow = state.amount > 0 && minReq !== null && state.amount < minReq;
                const isTop = !isBelow && !termUnknown(item) && maxRate > 0 && rankRateAt(item) === maxRate;
                const badgeClass = item.category === "certificates"
                    ? "bg-bordeaux-soft text-bordeaux border-bordeaux/20"
                    : item.category === "deposits"
                        ? "bg-gold-soft text-bordeaux border-gold/40"
                        : "bg-gold-soft text-gold-dark border-gold/30";
                const categoryLabel = item.category === "certificates" ? "شهادة ادخار" : item.category === "deposits" ? "وديعة لأجل" : "حساب توفير";
                // 14 Dec 2026: a category card (CIB certificates) and a service package (Al Baraka Tharaa) carry their own
                // type label instead of the section name. Only records that set typeLabel change; every other card keeps its badge.
                // 23 Dec 2026 (Mohamed, via main): the badge never ends on a dangling qualifier. «حتى» needs its
                // amount, so the badge carries the card's own top ceiling; a card with no published figure keeps
                // the section name alone instead of a word hanging with nothing after it.
                const _rtRaw = String(item.rateTypeLabel || "").replace(/\s*\(معدّل في[^)]*\)/, "").trim();
                const _rtCeil = /^(حتى|يصل إلى|لغاية|لحد أقصى)$/.test(_rtRaw);
                const _rtTop = (() => {
                    let m = null;
                    for (const t of (Array.isArray(item.tiers) ? item.tiers : [])) {
                        let r = null;
                        try { r = singleRate(t); } catch (e) { r = null; }
                        if (r === null || r === undefined) { const mm = String(t.rate || "").match(/[0-9]+(?:[.][0-9]+)?/); r = mm ? parseFloat(mm[0]) : null; }
                        if (r !== null && Number.isFinite(Number(r)) && (m === null || Number(r) > m)) m = Number(r);
                    }
                    if (m === null && Number.isFinite(Number(item.headlineRate))) m = Number(item.headlineRate);
                    return m;
                })();
                // 23 Dec 2026 (Mohamed, via main): a badge never says «غير متاح». Text that stands in for a
                // missing figure leaves the badge with the section name alone - no dangling dot, no status.
                const _rtStatus = /^(غير متاح|لا يوجد|لا تتوفر|—|-)/.test(_rtRaw);
                const _rtLabel = _rtCeil ? ((_rtTop !== null && _rtTop > 0) ? `حتى ${Number(_rtTop).toFixed(2)}%` : "") : (_rtStatus ? "" : _rtRaw);
                const badgeText = item.typeLabel || (_rtLabel ? `${categoryLabel} • ${_rtLabel}` : categoryLabel);

                const tiersHtml = (item.tiers && item.tiers.length) ? (() => {
                    const selOk = (item.tiers.length > 1 && !item.tiers.every(t => tierKind(t) === "band")) || !!item.segmentPick; const BI0 = (item.tiers.every(t => tierKind(t) === "band") || item.segmentPick) ? bandList(item) : null; const hitI = (BI0 && state.amount) ? ((pickBand(BI0.list, state.amount)) || {}).i : undefined;
                    const poL = payoutLine(item);
                    const cleanRate = r => String(r || "").replace(/\s*\((?:[^()]*(?:ينخفض|يرتفع|متدرج|يُصرف|يصرف|صرف)[^()]*)\)\s*$/g, "").trim();
                    // 13 Dec 2026 (Mohamed, on a phone): the rate broke after the dot ("17.50" / "%") because the
                    // «شريحتك» mark squeezed it. The rate never wraps now and the label takes the squeeze.
                    // 16 Dec 2026 (Mohamed, on a phone): the four-frequency rate line was wider than the phone, so
                    // the card pushed the page sideways and the figures were cut. Every figure stays unbroken (the
                    // 13 Dec rule) but the line wraps between figures instead of running off the card.
                    const rateCell = t => {
                        if (poL && tierKind(t) === "payout") return "";
                        // 21 Dec 2026 (main, on Mezo's re-check - item 3b): every tier row on the card goes through the
                        // same guard as the linked-tiers block. A tier whose source prints the rate as a formula in the
                        // label (AAIB's corridor certificate: «صرف شهري (سعر الكوريدور + 0.50%)») carries no rate text,
                        // and the row used to print «undefined» instead of saying the source has no number.
                        const _rt = tierRateText(t);
                        const rt = enRateText(String(/^السنة/.test(String(t.label || "")) ? cleanRate(_rt) : _rt).trim());
                        const bits = rt.split(/\s+([—/])\s+/);
                        return `<span class="font-extrabold text-bordeaux rt-cell">${bits.map((x, i) => i % 2 ? ` <span class="rt-d">${x}</span> ` : (x.length > 22 ? x : `<span class="rt-t">${x}</span>`)).join("")}</span>`;
                    };
                    // 19 Dec 2026 (Mohamed): one shape for every card - the segment is chosen from its own row
                    // in the table below, the way the Banque Misr card already works (a circle, the row is the
                    // button, the chosen row stays marked), not from a dropdown inside the box.
                    const rowH = (t, i) => selOk && (tierKind(t) === "tenor" || segTier(item, t)) ? `<button type="button" onclick="selectTier('${item.id}', ${i}, this)" aria-pressed="${TIER_SEL[item.id] === i}" class="tier-row tier-line w-full flex items-center justify-between gap-2 py-1.5 px-1.5 rounded-lg border-b border-gray-300/60 last:border-0 text-start cursor-pointer ${TIER_SEL[item.id] === i ? "tier-on" : ""}"><span class="font-bold text-gray-700 min-w-0"><span>${TIER_SEL[item.id] === i ? "●" : "○"}</span> <span>${t.label}</span>${hitI === i && !segTier(item, t) ? " <span class='text-[10px] font-extrabold text-bordeaux'>شريحتك</span>" : ""}</span>${rateCell(t)}</button>` : `<div${segTier(item, t) ? ` data-seg="${i}"` : ""} class="tier-line flex items-center justify-between gap-2 py-1 border-b border-gray-300/60 last:border-0 ${(segTier(item, t) ? segSelIdx(item) === i : hitI === i) ? "bg-bordeaux-soft/70 rounded-lg px-1.5" : ""}"><span class="font-bold text-gray-700 min-w-0">${hitI === i && !segTier(item, t) ? "<span class='text-bordeaux'>✓</span> " : ""}${t.label}${hitI === i && !segTier(item, t) ? " <span class='text-[10px] font-extrabold text-bordeaux'>شريحتك</span>" : ""}</span>${rateCell(t)}</div>`;
                    const bandRows = item.tiers.map((t, i) => ({ t, i })).filter(x => tierKind(x.t) === "band" && !segTier(item, x.t));
                    // 16 Dec 2026 (Mohamed): the payout frequency is picked in the dropdown inside the
                    // expected-return box only. Payout rows stay on the card as a published-rate table, never
                    // as a second, competing selector.
                    const pickRows = item.tiers.map((t, i) => ({ t, i })).filter(x => { const k = tierKind(x.t); return k === "tenor" || segTier(item, x.t); });
                    const payRows = item.tiers.map((t, i) => ({ t, i })).filter(x => tierKind(x.t) === "payout");
                    // Nothing left to show under the box (no amount bands, no picks, and the rate line already
                    // lists the frequencies) - the section goes away instead of leaving an empty header.
                    // 23 Dec 2026 (Mohamed, via main): a card whose minimum is above the amount used to be
                    // dropped here (its tier rows are skipped, so every row list was empty) - which is why the
                    // expanded list silently hid 31 cards at a small amount while the first six still showed
                    // them with their warning. A below-minimum card now keeps its card and its warning.
                    if (!bandRows.length && !pickRows.length && !(payRows.length && !poL) && !isBelow) return "";
                    // 22 Dec 2026 (Mohamed, via main): «أسبوعي 21% سنوياً» on one line can be read as a weekly
                    // rate. A card with a single published payout frequency names it and names the annual rate
                    // separately; a card with several keeps one row per frequency exactly as before.
                    const _paySingleRow = (t) => {
                        const _raw = String((t && t.rate) || "");
                        const m = _raw.match(/\d+(?:\.\d+)?\s*%/);
                        const lbl = String((t && t.label) || "").replace(/^(?:صرف|عائد)\s+/, "").trim();
                        // 28 Dec 2026 (Mohamed, via main): a row the bank publishes as a corridor formula carries
                        // only its margin as a number («سعر الكوريدور + 0.25%»). Printing that margin under
                        // «العائد السنوي» read as a 0.25% annual rate. The formula itself is what the row says.
                        const _isCorr = /كوريدور/.test(_raw) || /كوريدور/.test(lbl);
                        const _val = _isCorr ? _raw.replace(/\s*سنوياً\s*$/, "").trim() : (m ? m[0] : "");
                        const _cap = _isCorr ? (isEN() ? "Rate: " : "العائد: ") : (isEN() ? "Annual rate: " : "العائد السنوي: ");
                        return `<div class="tier-line flex items-center justify-between gap-2 py-1"><span class="font-bold text-gray-700 min-w-0">${isEN() ? "Payout frequency: " + trEn(lbl) : "دورية الصرف: " + lbl}</span><span class="font-black text-bordeaux whitespace-nowrap">${_cap}<bdi dir="ltr">${_val}</bdi></span></div>`;
                    };
                    const pickIsTenor = pickRows.some(x => tierKind(x.t) === "tenor");
                    const pickIsSeg = pickRows.some(x => segTier(item, x.t));
                    const visPick = pickIsSeg ? pickRows : pickRows.slice(0, 3), restPick = pickIsSeg ? [] : pickRows.slice(3);
                    // 19 Dec 2026 (Mohamed): a deposit that only picks a duration must not call its rows «شرائح».
                    const _unit = (pickIsTenor && !pickIsSeg && !bandRows.length) ? "المدة" : "الشريحة / المدة";
                    const _restLabel = _unit === "المدة" ? "عرض باقي المدد" : "عرض باقي الشرائح";
                    return `<div class="mt-3 pt-2 border-t border-gray-200">
                        <span class="text-[11px] font-bold text-gray-500 block mb-1">العائد حسب ${_unit}:</span>
                        ${bandRows.length ? `<div class="text-[10px] font-extrabold text-gray-500 block mb-1">حسب المبلغ — يُحدَّد تلقائيًا من المبلغ المدخل</div>
                        <div class="bg-gray-50 rounded-xl px-2.5 py-1.5 border border-gray-300 text-xs ${pickRows.length ? "mb-2" : ""}">${bandRows.map(x => rowH(x.t, x.i)).join("")}</div>` : ""}
                        ${(payRows.length && !poL) ? `<div class="text-[10px] font-extrabold text-gray-500 block mb-1">النسب المنشورة حسب دورية الصرف — تُختار من القائمة أعلى صندوق العائد</div>
                        <div class="bg-gray-50 rounded-xl px-2.5 py-1.5 border border-gray-300 text-xs ${pickRows.length ? "mb-2" : ""}">${payRows.length === 1 ? _paySingleRow(payRows[0].t) : payRows.map(x => rowH(x.t, x.i)).join("")}</div>` : ""}
                        ${pickRows.length ? `<div class="text-[10px] font-extrabold text-bordeaux block mb-1">${pickIsSeg ? "اختر قطاع العملاء — يُحسب العائد المتوقع وفق اختيارك" : "اختر المدة — يُحسب العائد المتوقع وفق اختيارك"}</div>
                        <div class="bg-gray-50 rounded-xl px-2.5 py-1.5 border border-gray-300 text-xs">${visPick.map(x => rowH(x.t, x.i)).join("")}
                        ${restPick.length ? `<div id="tier-box-${item.id}" class="${TIER_OPEN[item.id] ? "" : "hidden"}">${restPick.map(x => rowH(x.t, x.i)).join("")}</div>` : ""}</div>
                        ${restPick.length ? `<button type="button" onclick="toggleTiers('${item.id}')" class="mt-2 w-full flex items-center justify-between text-xs font-extrabold text-bordeaux bg-bordeaux-soft/60 hover:bg-bordeaux-soft px-3 py-2 rounded-xl transition cursor-pointer"><span>${_restLabel} (${restPick.length})</span><span id="tier-icon-${item.id}">${TIER_OPEN[item.id] ? "▲" : "▼"}</span></button>` : ""}` : ""}
                    ${linkedTiersHtml(item)}
                    </div>`;
                })() : "";

                return `
                    <article id="card-${item.id}" title="${isTop ? (state.amount ? "الأعلى عائداً ضمن المنتجات التي يناسب حدها الأدنى مبلغك" : "الأعلى عائداً ضمن النتائج") : ""}" class="${isBelow ? 'bg-gray-50 opacity-60' : 'bg-white'} rounded-2xl border ${isBelow ? 'border-dashed border-gray-300' : (isTop ? 'gold-border-glow border-2' : 'border-gray-300')} shadow-sm p-5 flex flex-col transition hover:shadow-md relative">
                        <div>
                        ${item.alertAr ? `<div class="mb-3 rounded-xl border border-amber-300 bg-amber-50 px-3 py-2 text-[11px] font-bold text-amber-900 leading-relaxed"><div class="mb-0.5">${item.alertLabel || "إشعار رسمي من البنك"}</div><div class="font-semibold">${item.alertAr}</div>${item.alertUrl ? `<a href="${item.alertUrl}" target="_blank" rel="noopener noreferrer" class="inline-block mt-1 underline">الإشعار الرسمي على موقع البنك ↗</a>` : ""}</div>` : ''}
                            <div class="flex items-start justify-between gap-3 mb-3">
                                <div class="flex items-center gap-3">
                                    ${renderBankLogo(bank)}
                                    <div>
                                        <span class="text-xs font-bold text-gray-500 block">${bank.nameAr}</span>
                                        ${item.islamic ? `<span class="inline-block text-[11px] font-extrabold px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-800 border border-emerald-300 mt-0.5 ml-1">إسلامي</span>` : ""}<span class="inline-block text-[11px] font-extrabold px-2 py-0.5 rounded-md border ${badgeClass} mt-0.5">
                                            ${badgeText}
                                        </span>
                                        ${isBelow ? `<span class="inline-block text-[11px] font-black px-2 py-0.5 rounded-md border border-gray-300 bg-gray-100 text-gray-600 mt-0.5 mr-1">حد أدنى ${fmtEgp(minReq)} جم</span>` : ''}
                                    </div>
                                </div>
                            </div>

                            <h3 class="text-base sm:text-lg font-black text-black leading-snug mb-3">
                                ${item.name}
                                ${item.subtitle ? `<span class="block text-xs sm:text-sm font-bold text-gray-500 mt-1">${item.subtitle}</span>` : ''}
                            </h3>

                            <div class="rb-box bg-gray-50 rounded-xl p-3 border border-gray-300 mb-3">
                                <button type="button" class="rb-info" aria-expanded="false" aria-label="أساس الترتيب">i</button>
                                ${(() => {
                                    // 10 Dec 2026 (Mohamed): one line per payout frequency replaces the range
                                    // headline, so the same numbers are never printed twice in the same box.
                                    const poL = payoutLine(item);
                                    const yL = poL ? "" : yearLine(item);
                                    const lab = (() => {
                                        if (item.basisUnknown) return "العائد المنشور كما ورد في المصدر";
                                        if (yL) return isEN() ? "Annual rate by year" : "معدل العائد السنوي حسب السنة";
                                        if (poL) return isEN() ? "Annual rate by payout frequency" : "معدل العائد السنوي حسب دورية الصرف";
                                        const h = termHit(item); const f = h ? flatOverTerm(h.t) : null;
                                        return f ? "العائد المنشور عن المدة (معادله السنوي بين قوسين)" : "معدل العائد السنوي";
                                    })();
                                    // 21 Dec 2026 (Mohamed's decision, option A): with an amount typed, the big
                                    // number on the card is the rate that actually applies to that amount - the
                                    // same figure the grid sorts on - and the published headline moves to a small
                                    // line under it, so the eye and the ranking can never disagree.
                                    // 21 Dec 2026 (main, round 2): the big number now takes the box even on a card
                                    // that also prints payout frequencies or a year-by-year breakdown; the small line
                                    // carries the published range (or the years as they are), never the same figure twice.
                                    // 21 Dec 2026 (main, round 3): the big number is the rate that applies to the typed
                                    // amount. A year-tiered certificate shows the average of its years (the figure the
                                    // card itself prints for the term); anything else shows the rate the calculator
                                    // returns for that amount, and only then the ranking figure.
                                    let _at = null;
                                    // 21 Dec 2026 (review team): an amount below the first published band has no
                                    // rate of its own. The card used to print the top band's rate as "your amount's
                                    // rate" while its own table said the amount falls in no band.
                                    const _BLb = bandList(item);
                                    const _hitb = (_BLb && state.amount) ? pickBand(_BLb.list, state.amount) : null;
                                    const _belowBands = !!(_BLb && state.amount && !_hitb);
                                    // 28 Dec 2026 (Mohamed, via main): «العائد على مبلغك» belongs only on a figure that
                                    // really applies to the typed amount. When the calculator declines to apply a rate
                                    // (a term still to pick, an amount below the row's own minimum, no published row)
                                    // the badge must not fall back to the card's ranking figure under that label.
                                    let _est = null, _estMin = null, _selMin = null, _declined = false;
                                    if (state.amount && !isBelow) {   // 1 Jan 2027: _est is needed even when the amount sits outside the bands - that is the capped case the two-rate badge reads
                                        try { _est = expectedReturn(item, state.amount); } catch (err) { _est = null; }
                                        const _es = _est ? String(_est.state || "") : "";
                                        const _er = (_est && _est.rate !== null && _est.rate !== undefined && Number.isFinite(Number(_est.rate)) && Number(_est.rate) > 0) ? Number(_est.rate) : null;
                                        _declined = !!_est && _er === null && /^(pickterm|tiermin|bandna|tenorna|tier|pickseg|freqna|below|belowcalc|mismatch|na)$/.test(_es);
                                        if (_es === "tiermin" && Number(_est.min) > 0) _estMin = Number(_est.min);
                                        // 28 Dec 2026 (Mohamed, via main): a card whose tiers carry a rate per payout
                                        // frequency (شهري 2.75 / ربع سنوي 3.25 / سنوي 3.75) kept the annual figure on
                                        // the badge whatever frequency the visitor chose. Once a frequency is picked
                                        // from the list, the rate expectedReturn computes for that pick is the badge.
                                        let _payChosen = null;
                                        try { const _ps = document.getElementById("pay-sel-" + item.id); if (_ps) _payChosen = _ps.value; } catch (e) {}
                                        if (_payChosen && _payChosen !== "y" && _er !== null) _at = _er;
                                        else {
                                            if (!_declined) {
                                                const _avg = tierYearAverage(item);
                                                if (_avg !== null && Number(_avg) > 0) _at = Number(_avg);
                                            }
                                            if (_at === null && _er !== null) _at = _er;
                                        }
                                        if (_at === null && !_declined) {
                                            const _r = rankRateAt(item);
                                            if (_r !== null && Number.isFinite(Number(_r)) && Number(_r) > 0) _at = Number(_r);
                                        }
                                    }
                                    const _hasAt = _at !== null && Number.isFinite(Number(_at)) && Number(_at) > 0;
                                    // 23 Dec 2026 (Mohamed, via main): the big number is the rate of the choice that
                                    // applies. A card whose every published row is a ceiling («يصل إلى») prints «حتى X%»
                                    // instead of a flat figure it cannot promise, and a card with a row chosen prints
                                    // that row's rate with the row's name underneath - never the same number twice.
                                    const _selIdx = TIER_SEL[item.id];
                                    const _selT = (_selIdx !== undefined && Array.isArray(item.tiers) && item.tiers[_selIdx]) ? item.tiers[_selIdx] : null;
                                    const _tAll = Array.isArray(item.tiers) ? item.tiers : [];
                                    const _allCeil = !_selT && _tAll.length > 0 && _tAll.every(t => /يصل إلى/.test(String(t.label || "")));
                                    const _rankR = rankRateAt(item);
                                    const _ceil = _allCeil && _rankR !== null && Number(_rankR) > 0;
                                    const _selR = (() => {
                                        if (!_selT) return null;
                                        // 28 Dec 2026 (Mohamed, via main): a chosen row whose own published minimum is
                                        // above the amount has no rate to apply - the badge states the minimum instead.
                                        let _sf = null; try { _sf = rowFloor(item, _selT); } catch (e) { _sf = null; }
                                        if (_sf && state.amount && Number(state.amount) < _sf) { _selMin = _sf; return null; }
                                        // 28 Dec 2026 (Mohamed, via main): a row the bank publishes as a corridor
                                        // formula («سعر الكوريدور − 0.25%») carries only a margin as its number. The
                                        // badge used to print that margin as the rate once the row was chosen; the
                                        // corridor rate (announced corridor plus/minus the margin) is the figure.
                                        const _stxt = String(_selT.rate || "") + " " + String(_selT.label || "");
                                        if (/كوريدور/.test(_stxt)) {
                                            try { const rt = rateFromText(_stxt); if (rt && Number.isFinite(Number(rt.rate)) && Number(rt.rate) > 0) return Number(rt.rate); } catch (e) {}
                                        }
                                        try { const r = singleRate(_selT); if (r !== null && r !== undefined && Number.isFinite(Number(r))) return Number(r); } catch (e) {}
                                        const m = String(_selT.rate || "").match(/[0-9]+(?:[.][0-9]+)?/);
                                        return m ? parseFloat(m[0]) : null;
                                    })();
                                    // the chosen row wins over the card's top figure, and a row the bank prints as a
                                    // ceiling («يصل إلى») reads «حتى X%» - the same word its own row carries.
                                    const _selCeil = _selT ? /يصل إلى/.test(String(_selT.label || "")) : false;
                                    const _baseR = _selR !== null ? _selR : (_hasAt ? Number(_at) : null);
                                    const _ceilFlag = _baseR !== null && (_selT ? _selCeil : _allCeil);
                                    const _big = _baseR === null ? termHeadline(item)
                                        : (_ceilFlag ? `حتى ${Number(_baseR).toFixed(2)}%` : `${Number(_baseR).toFixed(2)}%`);
                                    // 22 Dec 2026 (Mohamed, via main): a declining/stepped certificate prints its
                                    // own rate for each year in the box; the average of those years is not a rate the
                                    // bank publishes, so it moves into the (i) as «متوسط العائد المتوقع» and the box
                                    // shows the year rates.
                                    const _yrsHead = (typeof yearTiers === "function" ? yearTiers(item) : []);
                                    const _yrsHtml = _yrsHead.length >= 2
                                        ? _yrsHead.map(y => `<span class="block text-[13px] font-black text-bordeaux mt-0.5">${isEN() ? trEn(y.label) : y.label}: <bdi dir="ltr">${y.pct}%</bdi></span>`).join("")
                                        : "";
                                    const _minShow = _estMin || _selMin;
                                    const _minHtml = _minShow
                                        ? `<span class="block text-sm sm:text-base font-black text-gray-600 mt-0.5">${isEN() ? "Amount is below the minimum" : "المبلغ أقل من الحد الأدنى"}</span><span class="block text-[11px] font-bold text-gray-500 mt-0.5">${isEN() ? "Minimum: " : "الحد الأدنى: "}<bdi dir="ltr">${fmtEgp(_minShow)}</bdi> جم</span>`
                                        : "";
                                    // 1 Jan 2027 (Mohamed, via main): «لا عائد على هذا المبلغ» sat right above a box
                                    // that computed 11,450 EGP. A capped account (first 20,000 on the youth rate, the
                                    // excess on the savings tiers) has no single rate for the whole amount, so the badge
                                    // prints the two rates the calculator actually used, each with its own part, instead
                                    // of denying a return it is paying.
                                    const _ex = (_est && _est.excess && Number(_est.excess.rate) > 0 && Number(_est.rate) > 0) ? _est.excess : null;
                                    const _exHtml = _ex
                                        ? `<span class="block text-sm sm:text-base font-black text-bordeaux mt-0.5"><bdi dir="ltr">${Number(_est.rate).toFixed(2)}%</bdi> ${isEN() ? "on the first" : "على أول"} <bdi dir="ltr">${fmtEgp(_est.base)}</bdi>${isEN() ? "" : " جم"}</span>`
                                          + `<span class="block text-[12.5px] font-black text-gray-700 mt-0.5"><bdi dir="ltr">${Number(_ex.rate).toFixed(2)}%</bdi> ${isEN() ? "on the rest" : "على الباقي"} <bdi dir="ltr">${fmtEgp(_ex.amount)}</bdi>${isEN() ? "" : " جم"}${_ex.label ? (isEN() ? " — savings tier" : " — شريحة ") + String(_ex.label) : ""}</span>`
                                          + `<span class="block text-[11px] font-bold text-gray-500 mt-0.5">${isEN() ? "No single rate covers the whole amount: the return is the two parts added together." : "مفيش نسبة واحدة للمبلغ كله — العائد مجموع الجزئين."}</span>`
                                        : "";
                                    const _lab = _ex ? (isEN() ? "Rate on your amount (two rates)" : "العائد على مبلغك (نسبتان)")
                                        : _minShow ? (isEN() ? "Rate on your amount" : "العائد على مبلغك")
                                        : (_ceil || (_ceilFlag && !_selT)) ? (isEN() ? "Top published rate" : "أعلى عائد معلن")
                                        : ((_hasAt || _belowBands) ? (isEN() ? "Rate on your amount" : "العائد على مبلغك") : lab);
                                    const _sub = (_hasAt || _selR !== null) && !yL
                                        ? `<span class="block text-[11px] font-bold text-gray-500 mt-0.5">${_selT ? String(_selT.label || "") : termHeadline(item)}</span>`
                                        : "";
                                    const _below = (_belowBands && !_ex)
                                        ? `<span class="block text-sm sm:text-base font-black text-gray-500 mt-0.5">${isEN() ? "No return at this amount" : "لا عائد على هذا المبلغ"}</span><span class="block text-[11px] font-bold text-gray-500 mt-0.5">${termHeadline(item)}</span>`
                                        : "";
                                    const head = _ex ? _exHtml : _minHtml ? _minHtml : (_yrsHtml && !_belowBands)
                                        ? _yrsHtml
                                        : (_belowBands
                                            ? _below
                                            : (_hasAt
                                                ? `<span class="text-sm sm:text-base font-black text-bordeaux block mt-0.5">${_big}</span>${_sub}`
                                                : ((poL || yL) ? "" : `<span class="text-sm sm:text-base font-black text-bordeaux block mt-0.5">${_big}</span>`)));
                                    return `<span class="text-[11px] font-bold text-gray-500 block">${_lab}</span>${head}${_belowBands || (_yrsHtml && !_belowBands) ? "" : (_hasAt ? yL : (poL + yL))}`;
                                })()}
                                ${item.basisUnknown ? `<span class="block text-[11px] font-extrabold text-gray-600 mt-1 leading-relaxed">خارج ترتيب أعلى نسبة سنوية — الأساس غير منشور</span>` : ""}
                                <span class="rb-text" style="display:none">${rankBasisText(item)}</span>
                            </div>

                            ${erBoxHtml(item)}

                            <dl class="space-y-1.5 text-xs sm:text-sm">
                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">المدة:</dt>
                                    <dd class="font-bold text-gray-900 min-w-0 text-start">${item.duration}${termLine(item)}${item.durationNote && !termUnknown(item) ? `<span class="block text-[10px] font-bold text-gray-500 mt-0.5">${isEN() ? (item.durationNoteEn || item.durationNote) : item.durationNote}</span>` : ""}</dd>
                                </div>
                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">دورية الصرف:</dt>
                                    <dd class="font-bold text-gray-900 min-w-0 text-start">${(item.tiers || []).some(t => { const k = tierKind(t); return k === "tenor" || k === "payout"; }) ? payPickWhere(item) : item.payout}</dd>
                                </div>
                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">الحد الأدنى:</dt>
                                    <dd class="font-bold text-gray-900 min-w-0 text-start">${item.minAmount}</dd>
                                </div>
                                ${(!item.periodicFees || /^\s*(غير متاح|undefined|null)/.test(String(item.periodicFees))) ? "" : `<div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">المصاريف الدورية:</dt>
                                    <dd class="font-semibold text-gray-700 min-w-0 text-start">${item.feesUrl ? `<a href="${item.feesUrl}" data-href-ar="${item.feesUrl}" data-href-en="${item.feesUrlEn || item.feesUrl}" target="_blank" rel="noopener noreferrer" class="text-bordeaux underline hover:text-gold-dark">${item.periodicFees} ↗</a>` : item.periodicFees}</dd>
                                </div>`}
                                ${item.redemption ? `
                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">الاسترداد:</dt>
                                    <dd class="font-bold text-gray-900 min-w-0 text-start">${item.redemption}</dd>
                                </div>` : ""}
                            </dl>

                            ${tiersHtml}

                            ${(() => { const said = (item.notes || []).some(n => /للأفراد|للشركات|للهيئات|أشخاص اعتبارية|للأشخاص|individuals|companies|institutions|legal entities/i.test(String(n)));
                                const sb = (item.segment && !said) ? segBullet(item) : null;
                                const all = (sb ? [sb] : []).concat(item.notes || []);
                                // 19 Dec 2026 (Mohamed): the published effective date belongs in the card's own notes,
                                // never in the footer - the footer carries the review date only. A product whose page
                                // publishes no effective date says «غير مؤرخ» here, in the same place.
                                const _effSaid = all.some(n => /تسري|اعتباراً من|اعتبارا من|effective from/i.test(String(n)));
                                // 20 Dec 2026 (Mohamed): a date appears only when the bank publishes one. No published
                                // effective date means the card says nothing about it - no «غير مؤرخ», no substitute.
                                if (item.effectiveDate && !_effSaid) all.unshift('<span data-eff="1">' + (isEN() ? "Prices effective from " : "تسري الأسعار اعتباراً من ") + item.effectiveDate + '</span>');
                                return all.length ? `
                                <ul class="mt-3 space-y-1 text-[11px] text-gray-600 bg-gray-50 rounded-xl p-2.5 border border-gray-300 list-disc list-inside">
                                    ${all.map(n => `<li>${isEN() && typeof trEn === "function" ? (trEn(String(n)) || n) : n}</li>`).join("")}
                                </ul>
                            ` : ""; })()}

                            ${(item.ourNotes && item.ourNotes.length) ? `
                                <ul class="mt-2 space-y-1 text-[11px] text-bordeaux bg-bordeaux-soft/40 rounded-xl p-2.5 border border-bordeaux/20 list-disc list-inside">
                                    ${item.ourNotes.map(n => `<li>${isEN() ? "Our explanation: " : "شرح من عندنا: "}${n}</li>`).join("")}
                                </ul>
                            ` : ""}
                        </div>

                        <div style="margin-top:auto">
                        <button type="button" id="cmpbtn-${item.id}" onclick="cmpToggle('${item.id}')" class="cmp-btn${CMP.ids.includes(item.id) ? " on" : ""}" aria-pressed="${CMP.ids.includes(item.id)}">${CMP.ids.includes(item.id) ? "✓ في المقارنة" : "قارن"}</button>

                        <div class="mt-4 pt-3 border-t border-gray-200 flex flex-col gap-1 text-[11px]">
                            <div class="flex items-center justify-between gap-2">
                                <span class="px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-800 font-bold border border-emerald-200/60">
                                    ${item.sourceType}
                                </span>
                                <span class="text-gray-500 font-semibold">مراجعة: ${item.reviewedDate}</span>
                            </div>
                            <a href="${item.sourceUrl}" target="_blank" rel="noopener noreferrer" class="text-bordeaux hover:text-gold-dark font-extrabold underline block mt-1 leading-snug">
                                المصدر: ${item.sourceLabel} ↗
                            </a>
                            ${item.sourceUrl2 ? `<a href="${item.sourceUrl2}" target="_blank" rel="noopener noreferrer" class="text-bordeaux hover:text-gold-dark font-extrabold underline block mt-0.5 leading-snug">
                                ${isEN() ? "Product page" : (item.sourceLabel2 || "الصفحة الرسمية للبنك")} ↗
                                <span class="text-gray-500 font-semibold">— ${isEN() ? "reviewed" : "مراجعة"} ${item.reviewedDate2 || ""}</span>
                            </a>` : ""}
                        </div>
                        </div>
                    </article>
                `;
        }

        /* ===== 5 Dec 2026 (Mohamed): second calculator design =====
           Same state, same products, same expectedReturn()/termHeadline() the cards use, so a figure here
           can never disagree with a card. The old calculator stays in the page untouched. */

        function cbFillBanks() {
            const sel = document.getElementById("cb-bank"); if (!sel) return;
            // 19 Dec 2026 (stage B): the picker is prerendered with every bank. Until the full file is in
            // memory the page only knows the knowledge_base banks, so a rebuild here would cut the list
            // down (39 -> 14). Leave a richer prerendered list alone; the rebuild after the merge refreshes it.
            const known = Object.keys(KNOWLEDGE_BASE.banks || {}).length;
            if (sel.options.length > known + 2) return;
            // while the full file is still on its way, borrow the prerendered list from the grid filter so the
            // calculator offers every bank at first paint instead of only the ones knowledge_base knows.
            if (known < 30) {
                const bs = document.getElementById("bank-select");
                if (bs && bs.options.length > known + 2) {
                    const list = Array.from(bs.options).filter(o => o.value && o.value !== "ALL");
                    sel.innerHTML = `<option value="">اختر البنك من هنا</option><option value="ALL">جميع البنوك</option>` + list.map(o => `<option value="${o.value}">${o.textContent}</option>`).join("");
                    sel.value = state.selectedBank === "ALL" ? "" : state.selectedBank;
                    return;
                }
            }
            const counts = {};
            (KNOWLEDGE_BASE.products || []).forEach(p => { counts[p.bankId] = (counts[p.bankId] || 0) + 1; });
            // 13 Dec 2026 (Mohamed, via parent): Banque Misr sat pinned at the top of the list by hand.
            // It now takes its natural place with the rest of the banks.
            // 19 Dec 2026 (via main): a bank with no product has no business in a product picker - Citibank
            // Egypt keeps its bank record and its notice, but not a dead option here.
            const rest = Object.keys(KNOWLEDGE_BASE.banks || {}).filter(k => (counts[k] || 0) > 0)
                .sort((x, y) => (counts[y] || 0) - (counts[x] || 0) || String(bankOf(x).nameAr).localeCompare(String(bankOf(y).nameAr), "ar"));
            const label = k => { const b = KNOWLEDGE_BASE.banks[k] || {}; return `${b.nameAr || k}${b.abbr ? " (" + b.abbr + ")" : ""}`; };
            sel.innerHTML = `<option value="">اختر البنك من هنا</option><option value="ALL">جميع البنوك</option>` + rest.map(k => `<option value="${k}">${label(k)}</option>`).join("");
            sel.value = state.selectedBank === "ALL" ? "" : state.selectedBank;
        }
        function cbAmount(v) {
            state.amount = parseAmount(v);
            const old = document.getElementById("amount-input");
            if (old) old.value = state.amount ? fmtEgp(state.amount) : "";
            renderProducts();
        }
        window.cbAmount = cbAmount;
        // 6 Dec 2026 (Mohamed): the two small "مسح" buttons.
        function cbClearAmount() {
            const a = document.getElementById("cb-amount"); if (a) a.value = "";
            const o = document.getElementById("amount-input"); if (o) o.value = "";
            state.amount = 0; renderProducts();
            if (a) a.focus();
        }
        window.cbClearAmount = cbClearAmount;
        function cbClearTerm() {
            const wasEmpty = ["cb-d", "cb-mo", "cb-y"].every(id => { const el = document.getElementById(id); return !el || !String(el.value).trim(); });
            ["cb-d", "cb-mo", "cb-y"].forEach(id => { const el = document.getElementById(id); if (el) el.value = ""; });
            // 7 Dec 2026: clearing an already-empty term used to repaint the whole list for nothing.
            if (wasEmpty && !(Number(TERM_M) > 0)) { const y = document.getElementById("cb-y"); if (y) y.focus(); return; }
            cbTerm();
        }
        window.cbClearTerm = cbClearTerm;
        // 6 Dec 2026 (Mohamed): same small clear button next to the bank selector.
        function cbClearBank() {
            const sel = document.getElementById("cb-bank");
            if (!sel) return;
            sel.value = "";            // the "اختر البنك من هنا" option
            state.selectedBank = "ALL";
            renderProducts();
            sel.focus();
        }
        window.cbClearBank = cbClearBank;
        function cbTerm() {
            const gv = id => { const el = document.getElementById(id); const n = el ? parseInt(arDigits(el.value), 10) : 0; return Number.isFinite(n) && n > 0 ? n : 0; };
            const M = Math.min(360, Math.max(0, gv("cb-y") * 12 + gv("cb-mo") + gv("cb-d") / 30));
            // 7 Dec 2026: termSet() already repaints; calling renderProducts() again doubled the wait
            // (3.3 s on a throttled phone for one tap on "مسح").
            TERM_M = M; TERM_CHG = false;
            termAutoSel(); termUI();
            renderProducts();
        }
        window.cbTerm = cbTerm;
        function cbBank(v) { state.selectedBank = v || "ALL"; renderProducts(); }
        window.cbBank = cbBank;
        function cbIsl(on) { state.selectedMode = on ? "islamic" : "all"; renderProducts(); renderFunds(); renderOtherFunds(); }
        window.cbIsl = cbIsl;
        // 13 Dec 2026 (Mohamed): one button that puts the calculator back to its starting point - no amount, no
        // term, no product type, no rate nature, no bank, no Islamic-only - and the Egyptian pound.
        function cbReset() {
            if (typeof applyCurrency === "function") applyCurrency("egp", true);
            state.amount = 0; state.selectedType = "all"; state.selectedRate = "all";
            state.selectedBank = "ALL"; state.selectedMode = "all";
            ["cb-amount", "amount-input", "cb-d", "cb-mo", "cb-y", "term-d", "term-mo", "term-y"].forEach(id => {
                const el = document.getElementById(id); if (el) el.value = "";
            });
            const bs = document.getElementById("cb-bank"); if (bs) bs.value = "";
            const isl = document.getElementById("cb-isl"); if (isl) isl.checked = false;
            document.querySelectorAll(".filter-type-btn,.filter-rate-btn").forEach(b => {
                const on = b.dataset.type ? b.dataset.type === "all" : b.dataset.rate === "all";
                b.classList.toggle("active", on); b.classList.toggle("bg-bordeaux", on); b.classList.toggle("text-white", on);
                b.classList.toggle("border-bordeaux", on); b.classList.toggle("shadow-sm", on);
                b.classList.toggle("bg-gray-50", !on); b.classList.toggle("text-gray-700", !on); b.classList.toggle("border-gray-200", !on);
            });
            if (typeof termSet === "function") termSet(0);
            renderProducts(); renderFunds(); renderOtherFunds(); renderUnverified();
            const sec = document.getElementById("cb-section");
            if (sec) { const y = window.scrollY || document.documentElement.scrollTop; const top = Math.max(0, Math.round(sec.getBoundingClientRect().top + y - 8)); if (y > top + 40) window.scrollTo({ top: top, behavior: "smooth" }); }
        }
        window.cbReset = cbReset;

        function cbRender() {
            const panel = document.getElementById("cb-panel"); if (!panel) return;
            if (!document.getElementById("cb-bank").options.length) cbFillBanks();
            const bs = document.getElementById("cb-bank");
            if (bs && document.activeElement !== bs) { const want = state.selectedBank === "ALL" ? "" : state.selectedBank; if (bs.value !== want) bs.value = want; }
            // keep the two views in step whichever one was used last
            const cbA = document.getElementById("cb-amount");
            if (cbA && document.activeElement !== cbA) cbA.value = state.amount ? fmtEgp(state.amount) : "";
            const oldA = document.getElementById("amount-input");
            if (oldA && document.activeElement !== oldA) oldA.value = state.amount ? fmtEgp(state.amount) : "";
            document.querySelectorAll("#cb-type .cb-chip").forEach(b => { const on = (b.dataset.t || "all") === state.selectedType; b.classList.toggle("on", on); });
            document.querySelectorAll("#cb-rate-type .cb-chip").forEach(b => { const on = (b.dataset.r || "all") === state.selectedRate; b.classList.toggle("on", on); });
            const isl = document.getElementById("cb-isl"); if (isl) isl.checked = state.selectedMode === "islamic";
            // 18 Dec 2026 (Mohamed, via main): the site total lives in one line only (#compare-line).
            // This box used to repeat it, counted before the currency files arrived, so it read 844
            // while the line above read 1,135. The duplicate is gone; nothing else counts products here.

            const amt = Number(state.amount) || 0;
            // 19 Dec 2026 (stage B, caught in the live check): the full bank file now arrives on the first
            // calculator use, so for a few seconds the ranking would be built from the 43 products in
            // knowledge_base alone - it printed 20.64% and then corrected itself to 22.00%. A figure that
            // changes under the visitor's eyes is worse than a short wait, so until every bank is in memory
            // the panel says it is loading instead of ranking.
            // the same holds before the visitor types: with 43 of 843 products in memory the panel named a top
            // product that is not the top (20.64% instead of 22.00%), so it waits instead of naming one.
            if (state.selectedType !== "funds" && typeof egpRankingReady === "function" && !egpRankingReady()) {
                panel.innerHTML = `<div class="cb-hero"><div class="cb-eyebrow">${(isEN() ? (TOP_TITLES[state.selectedType] || TOP_TITLES.all)[1] : (TOP_TITLES[state.selectedType] || TOP_TITLES.all)[0])}</div><div class="cb-fig prompt">${isEN() ? "Loading the banks\u2019 data\u2026 one moment." : "جارٍ تحميل بيانات كل البنوك\u2026 لحظة."}</div></div>`;
                return;
            }
            const U = S("unit");
            const fmt = n => Number(n).toLocaleString("en-US");
            const bankName = p => (KNOWLEDGE_BASE.banks[p.bankId] || {}).nameAr || "";
            const bankAbbr = p => (KNOWLEDGE_BASE.banks[p.bankId] || {}).abbr || "";

            if (state.selectedType === "funds") {
                const fs = (KNOWLEDGE_BASE.funds || []).filter(f => (state.selectedBank === "ALL" || f.bankId === state.selectedBank) && (state.selectedMode !== "islamic" || f.islamic));
                // 7 Dec 2026 (Mohamed): this counter sits right above the fund cards, so it counts every card
                // shown (the documented funds plus the other-banks fund table) and follows the Arabic number rule.
                const fsOther = (((KNOWLEDGE_BASE.otherFunds || {}).rows) || []).filter(r => (state.selectedBank === "ALL" || r.bankId === state.selectedBank) && (state.selectedMode !== "islamic" || r.islamic));
                const fundTotal = fs.length + fsOther.length;
                panel.innerHTML = `<div class="cb-eyebrow">صناديق الاستثمار</div>
                    <div id="cb-rate" style="font-size:36px">${fundCountText(fundTotal)}</div>
                    <div id="cb-empty">${fundTotal ? "تفاصيل الصناديق في قسم «صناديق الاستثمار» أدناه. لا يوجد عائد متوقع محسوب لها لعدم نشر جدول شرائح خاص بها." : (state.selectedMode === "islamic" ? "لا توجد صناديق إسلامية موثقة في القائمة الحالية. أوقف «المنتجات الإسلامية فقط» لعرض كل الصناديق." : (isEN() ? "No funds announced for the selected bank." : "لا توجد صناديق معلنة للبنك المختار."))}</div>`;
                return;
            }

            // 6 Dec 2026 (Mohamed): this card is the comparison, so it ranks across every bank whatever the
            // bank selector says. It still follows currency, amount, term, return type and Islamic-only, and
            // keeps its existing product-type behaviour.
            // 7 Dec 2026 (Mohamed): the card title follows the product type, and the ranking follows the
            // currency, amount, term, rate type and Islamic switch — never the bank selector.
            const ttl = TOP_TITLES[state.selectedType] || TOP_TITLES.all;
            const title = isEN() ? ttl[1] : ttl[0];
            const list = topFilterList();

            // 6 Dec 2026 (Mohamed): the two بنك ناصر cumulative products have no published basis, so they are
            // outside the annual-rate ranking (top card and top-6). They keep their place in the grid and say
            // why they are out, so it does not read as an omission.
            const scored = [];
            const outsideRank = [];
            if (amt > 0) {
                list.forEach(p => {
                    const est = expectedReturn(p, amt);
                    if (est && est.state === "basisunknown") { outsideRank.push(p); return; }
                    const usable = est && (est.state === "ok" || (est.state === "pctvalue" && est.annualized));
                    if (usable && Number.isFinite(Number(est.rate)) && Number(est.rate) > 0) scored.push({ p: p, est: est });
                });
            } else {
                // 7 Dec 2026 (Mohamed): with no amount the card still shows the top product, ranked by the
                // published headline annual rate; only the expected-return line waits for an amount.
                list.forEach(p => {
                    const r = Number(rankRate(p));
                    if (Number.isFinite(r) && r > 0) scored.push({ p: p, est: { state: "rate", rate: r } });
                });
            }

            const srcLine = p => p.sourceUrl
                ? `<a id="cb-src" href="${String(p.sourceUrl).replace(/"/g, "&quot;")}" target="_blank" rel="noopener noreferrer">المصدر: ${srcLabel(p)} ↗ — مراجعة ${p.reviewedDate || ""}</a>`
                : `<span id="cb-src">المصدر: ${srcLabel(p)}</span>`;

            // 9 Dec 2026: a currency whose products have no published minimum amount cannot produce an
            // expected-return figure, so they fell out of the ranking completely and the card claimed there
            // was no confirmed annual rate while their rates were published. Rank them by the published
            // annual rate instead, and say plainly why the expected-return figure is missing.
            let rateOnly = false;
            if (!scored.length) {
                list.forEach(p => { const r = Number(rankRate(p)); if (Number.isFinite(r) && r > 0) scored.push({ p: p, est: { state: "rate", rate: r } }); });
                rateOnly = scored.length > 0;
            }
            if (!scored.length) {
                const msg = amt > 0
                    ? (isEN() ? "No confirmed annual rate in the matching products. Products whose bank publishes no rate basis are left out of the ranking — see their cards in the list below." : "لا توجد نسبة سنوية مؤكدة في المنتجات المطابقة. المنتجات التي لا ينشر البنك نسبتها الأساسية غير مشمولة في الترتيب.")
                    : (isEN() ? "No products match the current filters. Try another product type, term or rate type." : "لا توجد منتجات مطابقة للفلاتر الحالية. يرجى تغيير نوع الوعاء أو المدة أو البنك.");
                panel.innerHTML = `<div class="cb-eyebrow">${title}</div><div id="cb-empty">${msg}</div>`;
                return;
            }

            scored.sort((a, b) => Number(b.est.rate) - Number(a.est.rate));
            const top = scored[0];
            const min = productMinimum(top.p);
            // 5 Dec 2026 (review): the figures are the ones the card shows, read from expectedReturn itself.
            // A cumulative-at-maturity product has est.cum; a per-frequency one has est.multi; only a plain
            // annual rate turns into a monthly figure, and only when the product actually pays monthly.
            // 5 Dec 2026 (review, second pass): the figure is read from the card's own expected-return box,
            // so the panel can never print a number the card does not. A cumulative product shows its
            // maturity total, a monthly payer shows its monthly figure, and nothing invents a monthly line.
            // 6 Dec 2026: read the card's own figure and basis, minus the info button, so the panel never prints a stray "i".
            // 19 Dec 2026 (Mohamed, via main): the box read the figure as one block of text, so on a stepped
            // certificate the three year lines ran into each other («سنويًا» against «السنة الثانية»). Each
            // published year line keeps its own line here; the words and the numbers are untouched.
            const figBox = (() => { const t = document.createElement("div"); t.innerHTML = erBoxHtml(top.p) || ""; const bx = t.querySelector("[data-er]"); const f = t.querySelector(".er-f");
                const yrs = f ? Array.from(f.querySelectorAll(".er-yr")) : [];
                const fig = yrs.length ? yrs.map(y => `<span class="cb-yr">${y.textContent.trim()}</span>`).join("") : (f ? f.textContent.trim() : "");
                return { fig: fig, basis: bx ? (bx.getAttribute("data-basis") || "").trim() : "" }; })();
            const cells = [
                [top.p.duration, "المدة"],
                [String(top.p.payout || "—"), "دورية الصرف"],
                [min !== null ? fmt(min) + " " + U : "—", "الحد الأدنى"]
            ];
            // a declining certificate pays its headline rate in the first year only
            // 9 Dec 2026: name the payout frequency the headline rate belongs to. The headline is the rate the
            // card itself prints for the payout in the table, so it is read from the tier with the same figure.
            const _hr = Number(top.p.headlineRate);
            const payTier = (top.p.tiers && top.p.tiers.length > 1)
                ? ((top.p.tiers.find(t => Math.abs(parseFloat(String(t.rate)) - _hr) < 1e-9)) || null)
                : null;
            // 12 Dec 2026 (main, relayed from Mohamed): a product whose bank publishes a ceiling only (CA's
            // daily account and the Ahlan accounts) must read as a ceiling in the calculator, never as a
            // confirmed return. The flag lives on the product as ceilingOnly.
            const ceilNote = top.p.ceilingOnly ? (isEN() ? "The bank publishes a ceiling only: the rate is the maximum, the return rises with the deposit size, and the tier ladder is not published." : "البنك ينشر سقفًا فقط: النسبة المذكورة هي الحد الأقصى، والعائد متزايد حسب حجم الإيداع، ولا ينشر سلم الشرائح.") : "";
            const ceilWord = top.p.ceilingOnly ? (isEN() ? "up to " : "حتى ") : "";
            const declineNote = /متناقص/.test(String(top.p.name || "") + " " + String(top.p.subtitle || "") + " " + String(top.p.rateTypeLabel || "")) ? "السنة الأولى" : "";

            const byBank = {};
            scored.forEach(x => { const k = x.p.bankId; if (!byBank[k] || Number(x.est.rate) > Number(byBank[k].est.rate)) byBank[k] = x; });
            const bars = Object.keys(byBank).map(k => byBank[k]).sort((a, b) => Number(b.est.rate) - Number(a.est.rate)).slice(0, 6);
            const maxR = Number(bars[0].est.rate) || 1;

            panel.innerHTML = `<div class="cb-hero">
                <div class="cb-eyebrow">${title}</div>
                <div id="cb-rate">${ceilWord}${Number(top.est.rate).toFixed(2)}%</div>
                ${ceilNote ? `<div class="cb-rate-note">${ceilNote}</div>`
                    : declineNote ? `<div class="cb-rate-note">${declineNote}</div>`
                    : (payTier ? `<div class="cb-rate-note">${isEN() ? "The rate above is for " + ((typeof trEn === "function" && trEn(payTier.label)) || payTier.label).toLowerCase() + " payout — the other frequencies are on the card" : "المعدل أعلاه لدورية «" + payTier.label + "» — باقي الدوريات على الكارت"}</div>` : "")}
                <div id="cb-prod">${top.p.name}<span>${bankName(top.p)}${bankAbbr(top.p) ? " (" + bankAbbr(top.p) + ")" : ""}</span></div>
                ${amt > 0 && !rateOnly
                    ? `<div class="cb-fig">${ceilWord}${figBox.fig}</div><div class="cb-basis">${figBox.basis}</div>`
                    : rateOnly
                    ? `<div class="cb-fig prompt">${isEN() ? "Expected return is not calculated: the bank does not publish a minimum amount for this product. The rate above is the published annual rate." : "العائد المتوقع غير محسوب: البنك لا ينشر حدًا أدنى للمبلغ لهذا المنتج. النسبة أعلاه هي السنوية المعلنة."}</div>`
                    : `<div class="cb-fig prompt">${isEN() ? "Enter the amount to show the expected return" : "اكتب المبلغ لإظهار العائد المتوقع"}</div>`}
                </div>
                <div class="cb-stats">${cells.map(c => `<div class="cb-stat"><b>${c[0]}</b><i>${c[1]}</i></div>`).join("")}</div>
                ${srcLine(top.p)}
                <div class="cb-bars-wrap"><div class="cb-bars-h">${isEN() ? (amt > 0 ? "Top 6 banks for your amount" : "Top 6 banks by annual rate") : (amt > 0 ? "أفضل 6 بنوك على مبلغك" : "أفضل 6 بنوك بالنسبة السنوية")}</div>
                <div class="cb-bars">${bars.map((x, i) => `<div class="cb-bar-row"><div class="cb-bar-name">${bankName(x.p)}</div><div class="cb-bar-track"><div class="cb-bar${i === 0 ? " top" : ""}" style="width:${Math.max(6, Math.round(Number(x.est.rate) / maxR * 100))}%"></div></div><div class="cb-bar-v">${Number(x.est.rate).toFixed(2)}%</div></div>`).join("")}</div></div>
                ${amt > 0 && !rateOnly ? `<div class="cb-outside-note">أرقام تقديرية محسوبة على المبلغ المختار، وليست مرتبطة بالبنك المحدد في اختياراتك.</div>` : ""}`;
        }
        window.cbRender = cbRender;

        // 8 Dec 2026 (Mohamed): the source label comes from the data, and the line around it is translated at
        // build time, so the label itself has to be looked up here or the English page shows it in Arabic.
        function srcLabel(p) {
            const raw = (p && p.sourceLabel) || "—";
            if (typeof LANG !== "undefined" && LANG === "en" && typeof trEn === "function") {
                const t = trEn(raw);
                if (t) return t;
            }
            return raw;
        }
        // 23 Dec 2026 (Mohamed, via main): the rows were in the DOM but the inline onclick called a name the
        // browser could not see, so «عرض باقي المدد» opened onto nothing. The function is exported like the rest.
        function toggleTiers(id) {
            const box = document.getElementById(`tier-box-${id}`);
            const icon = document.getElementById(`tier-icon-${id}`);
            TIER_OPEN[id] = box.classList.contains("hidden");
            if (box.classList.contains("hidden")) {
                box.classList.remove("hidden");
                icon.textContent = "▲";
            } else {
                box.classList.add("hidden");
                icon.textContent = "▼";
            }
        }
        window.toggleTiers = toggleTiers;

        function renderFunds() {
            const grid = document.getElementById("funds-grid");
            // 7 Dec 2026 (Mohamed): the Islamic-only switch now covers investment funds too.
            const fundsList = filterByBank(KNOWLEDGE_BASE.funds, fund => (KNOWLEDGE_BASE.banks[fund.bankId] || {}).nameAr)
                .filter(f => state.selectedMode !== "islamic" || f.islamic);
            if (fundsList.length === 0) {
                const otherRows = (((KNOWLEDGE_BASE.otherFunds || {}).rows) || []).filter(r =>
                    (state.selectedBank === "ALL" || r.bankId === state.selectedBank) &&
                    (state.selectedMode !== "islamic" || r.islamic));
                grid.innerHTML = otherRows.length ? "" : `
                    <div class="col-span-full bg-white rounded-2xl border border-gray-200 p-6 text-center">
                        <p class="text-sm font-extrabold text-gray-800">${state.selectedMode === "islamic" ? "لا توجد صناديق استثمار إسلامية موثقة لهذا البنك حالياً." : "لا توجد صناديق استثمار موثقة لهذا البنك حالياً."}</p>
                    </div>
                `;
                return;
            }
            grid.innerHTML = fundsList.map(fund => {
                const bank = bankOf(fund.bankId);
                return `
                    <article class="bg-gray-50/70 rounded-2xl border border-gray-200 p-5 flex flex-col justify-between">
                        <div>
                            <div class="flex items-center gap-3 mb-3">
                                ${renderBankLogo(bank)}
                                <div>
                                    <span class="text-xs font-bold text-gray-600 block">${bank.nameAr}</span>
                                    <span class="inline-block text-[11px] font-bold bg-blue-50 text-blue-800 border border-blue-200 px-2 py-0.5 rounded-md mt-0.5">
                                        ${fund.type}
                                    </span>
                                </div>
                            </div>

                            <h3 class="text-sm sm:text-base font-black text-black leading-snug mb-3">
                                ${fund.officialName}
                            </h3>

                            <div class="bg-white rounded-xl p-3 border border-gray-200 mb-3 space-y-1">
                                <span class="text-[11px] font-bold text-gray-500 block">الأداء المنشور (غير مضمون)</span>
                                <span class="text-sm font-black text-bordeaux block">${String(fund.publishedPerformance).replace(/^سعر الوثيقة المعلن:\s*[\d.,]+\s*جم\s*\((.*)\)\s*$/, "$1")}</span>
                                <span class="text-[11px] text-gray-500 block">${fund.performancePeriod}</span>
                            </div>

                            <dl class="space-y-1.5 text-xs">
                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">سعر الوثيقة المعلن:</dt>
                                    <dd class="font-extrabold text-gray-900 min-w-0 text-start" data-fid="${fund.id}">${fund.navPrice}</dd>
                                </div>
                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold shrink-0 whitespace-nowrap">مدير الاستثمار:</dt>
                                    <dd class="font-bold text-gray-800 min-w-0 text-start">${fund.manager}</dd>
                                </div>
                            </dl>

                            ${fund.isDailySubscription ? `
                                <div class="mt-3 bg-amber-50 border border-amber-200 rounded-xl p-2.5 text-[11px] font-bold text-amber-900 leading-relaxed">
                                    تنبيه الاكتتاب: قد يتوقف الاكتتاب في هذا الصندوق مؤقتًا عند بلوغ حده الأقصى. يُرجى التأكد من فرعك قبل الاستثمار.
                                </div>
                            ` : ''}
                        </div>

                        <div class="mt-4 pt-3 border-t border-gray-200/80 flex items-center justify-between gap-2 text-[11px]">
                            <a href="${fund.sourceUrl}" target="_blank" rel="noopener noreferrer" class="text-bordeaux hover:underline font-extrabold truncate">
                                ${fund.sourceLabel} ↗
                            </a>
                            <span class="text-gray-500 shrink-0">مراجعة: ${fund.reviewedDate}</span>
                        </div>
                    </article>
                `;
            }).join("");
        }

        function renderOtherFunds() {
            const wrap = document.getElementById("other-funds-wrap");
            const of = KNOWLEDGE_BASE.otherFunds;
            if (!of || !of.rows) { wrap.classList.add("hidden"); return; }
            const rows = of.rows.filter(r => (state.selectedBank === "ALL" || r.bankId === state.selectedBank) && (state.selectedMode !== "islamic" || r.islamic));
            if (rows.length === 0) { wrap.classList.add("hidden"); return; }
            wrap.classList.remove("hidden");
            document.getElementById("other-funds-meta").innerHTML =
                `بيانات حتى ${of.asOf} · المصدر: <a href="${of.sourceUrl}" target="_blank" rel="noopener noreferrer" class="text-bordeaux font-extrabold hover:underline">${of.sourceLabel} ↗</a>`;
            document.getElementById("other-funds-cards").innerHTML = rows.map(r => {
                const b = KNOWLEDGE_BASE.banks[r.bankId] || {};
                return `<div class="rounded-xl border border-gray-200 bg-gray-50 p-3"><div class="flex items-center justify-between gap-2"><span class="text-[11px] font-extrabold text-gray-600">${b.nameAr || r.bankId}</span><span class="text-[10px] font-bold px-2 py-0.5 rounded-md bg-white border border-gray-200">${r.type}</span></div><div class="font-extrabold text-gray-900 text-sm mt-1" dir="ltr" style="text-align:start">${r.name}</div><div class="text-xs mt-1 flex items-center gap-1.5"><span class="text-gray-500">سعر الوثيقة</span><b>${r.nav}</b></div><div class="grid grid-cols-4 gap-1 mt-2 text-center">${[["4 أسابيع", r.w4], ["منذ بداية العام", r.ytd], ["سنة", r.y1], ["3 سنوات", r.y3]].map(x => `<div class="bg-white rounded-lg border border-gray-100 p-1"><div class="text-[9px] text-gray-500 leading-tight">${x[0]}</div><div class="text-[11px] font-extrabold" dir="ltr">${x[1]}</div></div>`).join("")}</div></div>`;
            }).join("");
        }

        function renderUnverified() {
            const grid = document.getElementById("unverified-grid");
            const section = document.getElementById("unverified-section");
            const allRows = (KNOWLEDGE_BASE.unverifiedProducts || []).filter(item => !item.discontinued);
            // 6 Dec 2026: with no visible rows the whole section is hidden (a permanent "nothing here" card reads as a bug)
            if (section) section.classList.toggle("hidden", allRows.length === 0);
            if (allRows.length === 0) { grid.innerHTML = ""; return; }
            const unverifiedList = filterByBank(allRows, item => item.bankName);
            if (unverifiedList.length === 0) {
                grid.innerHTML = `
                    <div class="col-span-full bg-white rounded-2xl border border-[#B8BDC3]/60 p-6 text-center">
                        <p class="text-sm font-extrabold text-[#262A30]">لا توجد أوعية قيد التحقق الرسمي لهذا البنك حالياً.</p>
                    </div>
                `;
                return;
            }
            grid.innerHTML = unverifiedList.map(item => `
                <article class="unverified-card rounded-2xl p-4 flex flex-col justify-between">
                    <div>
                        <div class="flex items-center justify-between gap-2 mb-1.5">
                            <span class="text-xs font-extrabold text-[#262A30]">${item.bankName}</span>
                            <span class="text-[11px] font-bold bg-[#EAE6E0] text-[#262A30] px-2 py-0.5 rounded">غير مؤكد</span>
                        </div>
                        <h3 class="text-sm sm:text-base font-black text-black mb-2">${item.productName}</h3>
                        <p class="text-sm font-extrabold text-[#262A30] mb-2">${item.unverifiedRate}</p>
                    </div>
                    <p class="text-xs text-gray-600 pt-2 border-t border-[#B8BDC3]/30">
                        المصدر: لا يوجد مصدر رسمي موثوق 100% — ${item.note}
                    </p>
                </article>
            `).join("");
        }

        function cairoParts(d) {
            const f = new Intl.DateTimeFormat("en-GB", { timeZone: "Africa/Cairo", weekday: "short", hour: "2-digit", minute: "2-digit", year: "numeric", month: "2-digit", day: "2-digit", hourCycle: "h23" });
            const o = {}; f.formatToParts(d).forEach(x => o[x.type] = x.value);
            return o;
        }
        function fxFmt(iso, dateOnly) {
            const o = cairoParts(new Date(iso));
            return `${o.year}-${o.month}-${o.day}` + (dateOnly ? "" : ` ${o.hour}:${o.minute}`);
        }
        // سياسة الحداثة: في ساعات العمل (الأحد-الخميس 08:15-16:45 بتوقيت القاهرة) تُخفى القراءة القديمة، وخارجها أي قراءة أقدم من 72 ساعة.
        // 29 Dec 2026 (Mohamed, via main): the window stays at 30 minutes. NBE/CIB/QNB are now captured every 15 minutes
        // like BM and CBE, so a 30-minute window keeps the table visible all day without ever showing an old price.
        const FX_FRESH_MINUTES = 30;
        function fxState(bankKey) {
            const st = (KNOWLEDGE_BASE.fxStatus || {})[bankKey];
            if (!st || !st.readAt) return { stale: true, readAt: null };
            const rd = new Date(st.readAt), now = new Date();
            const o = cairoParts(now), mins = parseInt(o.hour, 10) * 60 + parseInt(o.minute, 10);
            const inHours = ["Sun", "Mon", "Tue", "Wed", "Thu"].includes(o.weekday) && mins >= 8 * 60 + 15 && mins <= 16 * 60 + 45;
            const ageMin = (now - rd) / 60000;
            const stale = isNaN(ageMin) || (inHours ? ageMin > FX_FRESH_MINUTES : ageMin > 72 * 60) || (st.dateOnly && inHours);
            return { stale, readAt: st.readAt, dateOnly: !!st.dateOnly, auto: !!st.auto };
        }
        window.fxState = fxState;

        function renderFxRates(bankKey = "BM") {
            const data = KNOWLEDGE_BASE.fxRates[bankKey] || KNOWLEDGE_BASE.fxRates.BM;
            const fs = fxState(bankKey in KNOWLEDGE_BASE.fxRates ? bankKey : "BM");
            document.getElementById("fx-timestamp").textContent = `${data.entityName} • ${data.timestamp}`;
            document.getElementById("fx-read").textContent = fs.readAt
                ? (fs.auto ? `آخر فحص للمصدر: ${fxFmt(fs.readAt, false)} (توقيت القاهرة)` : `آخر قراءة للصفحة الرسمية: ${fxFmt(fs.readAt, fs.dateOnly)} (توقيت القاهرة)`)
                : "";
            document.getElementById("fx-delay-note").textContent = fs.auto
            document.getElementById("fx-delay-note").textContent = "تنبيه: قد تتأخر الأسعار المعروضة من 15 إلى 30 دقيقة عن الأسعار المعلنة. قبل أي قرار، راجع الموقع الرسمي للبنك المختار.";
            const linkEl = document.getElementById("fx-source-link");
            linkEl.href = data.sourceUrl;

            // 10 Dec 2026: the English page was printing the Arabic currency names (the names live in
            // data/knowledge_base.json in Arabic). Translate the code to an English label on EN pages.
            const FX_EN = {USD:"US Dollar",EUR:"Euro",GBP:"British Pound",AED:"UAE Dirham",AUD:"Australian Dollar",
                BHD:"Bahraini Dinar",CAD:"Canadian Dollar",CHF:"Swiss Franc",CNY:"Chinese Yuan",DKK:"Danish Krone",
                INR:"Indian Rupee",JOD:"Jordanian Dinar",JPY:"Japanese Yen (100)",KWD:"Kuwaiti Dinar",NOK:"Norwegian Krone",
                OMR:"Omani Rial",QAR:"Qatari Riyal",SAR:"Saudi Riyal",SEK:"Swedish Krona"};
            const fxName = (c) => document.documentElement.classList.contains("lang-en") ? (FX_EN[c.code] || c.name) : c.name;
            const tbody = document.getElementById("fx-table-body");
            const thead = document.getElementById("fx-table-head");
            const th = "py-2.5 px-1 sm:px-4 font-extrabold";
            const NA = "غير متاح", NA2 = "غير متاح في المصدر", isNA = v => v === NA || v === NA2;
            // 29 Dec 2026 (Mohamed, via main): the banks print 0 in the cash column for a currency they do not
            // trade in cash (BM bulletin and QNB both print 0.0000 while the transfer column carries a real price).
            // A published zero is not a price, so it reads «غير متاح في المصدر» like any other missing figure.
            const isZero = v => { const n = parseFloat(String(v).replace(/,/g, "")); return !isNaN(n) && n === 0; };
            const num = (x, cls) => (isNA(x) || isZero(x))
                ? `<td class="py-3 px-1.5 sm:px-4 text-[10px] sm:text-xs font-bold text-gray-400 whitespace-nowrap">غير متاح في المصدر</td>`
                : `<td class="py-3 px-1 sm:px-4 text-[11px] sm:text-base font-extrabold font-mono whitespace-nowrap ${cls}" dir="ltr" style="text-align:right">${x}</td>`;
            thead.innerHTML = `
                <tr class="bg-gray-50 text-gray-700 text-xs sm:text-sm border-b border-gray-200">
                    <th class="${th} rounded-tr-xl">العملة</th>
                    <th class="${th} hidden sm:table-cell">الرمز</th>
                    <th class="${th}">سعر الشراء (ج.م)</th>
                    <th class="${th} rounded-tl-xl">سعر البيع (ج.م)</th>
                </tr>`;
            // البنوك ذات النشرتين (بنكنوت/تحويل): المعروض أسعار البنكنوت فقط
            // 31 Dec 2026 (Mohamed, via main): the table lists exactly the currencies the bank lists, even the
            // ones it prints without a price (a printed 0 becomes «غير متاح في المصدر»). A currency the bank's
            // cash table does not carry at all (no cash object) stays out, as before.
            const rates = data.currencies
                .map(c => ({ c, p: c.cash || { buy: c.buy, sell: c.sell } }))
                .filter(x => x.c.cash ? true : !(isNA(x.p.buy) && isNA(x.p.sell)));
            if (fs.stale) {
                tbody.innerHTML = `<tr><td colspan="4" class="py-6 px-3 text-center text-sm font-bold text-gray-500">غير متاح: الأسعار مخفية لأن آخر قراءة أقدم من الحد المسموح، ولا نعرض رقماً غير حديث.</td></tr>`;
                return;
            }
            tbody.innerHTML = rates.map(({ c, p }) => `
                <tr class="hover:bg-gray-50 transition">
                    <td class="py-3 px-1 sm:px-4 font-bold text-gray-900">
                        <div class="flex items-center gap-1.5 sm:gap-2">
                            <img src="${flagSrc(c.flagUrl)}" alt="${fxName(c)}" loading="lazy" class="w-5 h-3.5 sm:w-6 sm:h-4 object-cover rounded-xs border border-gray-200 shrink-0"
                                 onerror="this.style.display='none'">
                            <span class="text-xs sm:text-base"><span class="sm:hidden block text-[10px] font-mono text-gray-500" dir="ltr" style="text-align:right">${c.code}</span>${fxName(c)}${c.unit ? ` <span class="text-gray-500 font-bold">(${c.unit})</span>` : ""}${c.note ? `<span class="block text-[10px] font-semibold text-gray-500">${c.note}</span>` : ""}</span>
                        </div>
                    </td>
                    <td class="hidden sm:table-cell py-3 px-4 font-mono font-bold text-gray-600 text-base">${c.code}</td>
                    ${num(p.buy, "text-emerald-700") + num(p.sell, "text-bordeaux")}
                </tr>
            `).join("");
        }

        function renderSwiftTable(query = "") {
            // 13 Dec 2026: isNA lives inside renderFxTable, so the SWIFT table threw "isNA is not defined"
            // and its body stayed empty on the live page. Each renderer keeps its own copy.
            const isNA = v => v === "غير متاح" || v === "غير متاح في المصدر";
            const entities = KNOWLEDGE_BASE.swiftEntities.slice().sort((x, y) => (x.abbr === "CBE" ? -1 : y.abbr === "CBE" ? 1 : 0) || (x.abbr === "Egypt Post" ? 1 : y.abbr === "Egypt Post" ? -1 : 0));
            const validCount = entities.filter(e => e.swift && !isNA(e.swift) && (e.swift.length === 8 || e.swift.length === 11)).length;

            const q = query.trim().toLowerCase();
            const filtered = entities.filter(e =>
                !q ||
                e.nameAr.toLowerCase().includes(q) ||
                (e.abbr || "").toLowerCase().includes(q) || e.nameEn.toLowerCase().includes(q) ||
                e.swift.toLowerCase().includes(q)
            );

            const tbody = document.getElementById("swift-table-body");
            if (filtered.length === 0) {
                tbody.innerHTML = `<div class="py-6 text-center text-gray-500 font-bold text-sm">لا توجد جهة مطابقة لبحثك.</div>`;
                return;
            }

            tbody.innerHTML = filtered.map((e, idx) => {
                const isAvailable = !isNA(e.swift);
                const bk = e.bankId && KNOWLEDGE_BASE.banks[e.bankId] && KNOWLEDGE_BASE.banks[e.bankId];
                const logoUrl = e.logo || (bk && bk.logoUrl) || "";
                const dark = e.logo ? !!e.logoDark : !!(bk && bk.logoDark);
                const tile = `<div class="shrink-0 w-20 h-11 rounded-lg border border-gray-200 bg-white overflow-hidden" style="position:relative">
                           <span class="text-bordeaux font-black text-xs px-1 text-center" dir="ltr" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;line-height:1.1;background:var(--eb-bg-2)">${e.abbr}</span>
                           ${logoUrl ? `<img src="${thumbLogo(logoUrl)}" alt="شعار ${e.nameAr}" loading="lazy" decoding="async" style="position:absolute;inset:0;width:100%;height:100%;padding:6px;object-fit:contain;background:var(--eb-white);opacity:0;transition:opacity .2s" onload="this.style.opacity=1"
                                onerror="if(this.src.indexOf('/logos/t/')>0&amp;&amp;!this.dataset.r){this.dataset.r=1;this.src='${logoUrl}';return;}this.remove()">` : ""}
                       </div>`;
                const copyBtn = isAvailable ? `<button type="button" onclick="copySwift(this, '${e.swift}')" class="shrink-0 text-[11px] font-extrabold bg-bordeaux-soft text-bordeaux border border-bordeaux/20 hover:bg-bordeaux hover:text-white rounded-lg px-2.5 py-1 transition">نسخ</button>` : '';
                return `
                    <div class="swift-grid items-center py-3 px-3 sm:px-4 hover:bg-gray-50 transition">
                        <div class="hidden sm:block text-center font-bold text-gray-400 text-xs">${idx + 1}</div>
                        <div class="swift-name flex items-center gap-3 min-w-0">
                            ${tile}
                            <div class="min-w-0 font-extrabold text-gray-900 text-sm leading-snug">${e.nameAr} ${(e.nameAr.toLowerCase().includes(String(e.abbr).toLowerCase()) || String(e.nameEn||'').toLowerCase().includes(String(e.abbr).toLowerCase())) ? '' : `<span class="text-gray-500 font-bold whitespace-nowrap" dir="ltr">· ${e.abbr}</span>`}</div>
                        </div>
                        <div class="swift-code flex items-center gap-2 justify-start" dir="ltr">
                            <span class="font-mono font-black text-sm whitespace-nowrap ${isAvailable ? 'text-bordeaux' : 'text-gray-400'}">${e.swift}</span>
                            ${copyBtn}
                        </div>
                        <a href="${e.url}" target="_blank" rel="noopener noreferrer" class="swift-site text-xs font-bold text-gold-dark hover:underline truncate text-left" dir="ltr">
                            ${e.url.replace('https://', '').replace(/\/$/, '')} ↗
                        </a>
                    </div>
                `;
            }).join("");
        }
    window.__ebLazyMod = {
        renderProducts,
        fitErFigure,
        dedupeEffNotes,
        fitErFigures,
        curDupFilter,
        paintGrid,
        segBullet,
        productCardHtml,
        cbFillBanks,
        cbAmount,
        cbClearAmount,
        cbClearTerm,
        cbClearBank,
        cbTerm,
        cbBank,
        cbIsl,
        cbReset,
        cbRender,
        srcLabel,
        toggleTiers,
        renderFunds,
        renderOtherFunds,
        renderUnverified,
        cairoParts,
        fxFmt,
        fxState,
        renderFxRates,
        renderSwiftTable
    };
})();
