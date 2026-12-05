        // 5 Dec 2026: tier rows must react to the tap instantly. Before, the row only repainted after the
        // whole product list was re-rendered, so on a phone the selection (and the red highlight) lagged
        // behind the tap. Now the tapped row is painted immediately and the state change + re-render are
        // deferred to the next frame.
        selectTier = function (id, i, el) {
            if (el && el.classList) {
                const on = !el.classList.contains("tier-on");
                el.classList.toggle("tier-on", on);
                el.setAttribute("aria-pressed", on ? "true" : "false");
                const g = el.querySelector("span > span");
                if (g) g.textContent = on ? "●" : "○";
            }
            // 5 Dec 2026: every pick re-renders the whole list, which lets Chrome's scroll anchoring shift the
            // page under the finger. Keep the tapped row at the same spot on screen so nothing appears to jump.
            const yBefore = el && el.getBoundingClientRect ? el.getBoundingClientRect().top : null;
            const run = function () {
                termPick(id, i);
                if (yBefore === null) return;
                const rows = document.querySelectorAll('[onclick*="selectTier(\'' + id + '\'"]');
                const row = rows[i];
                if (!row) return;
                const dy = row.getBoundingClientRect().top - yBefore;
                if (Math.abs(dy) > 1) window.scrollBy(0, dy);
            };
            if (window.requestAnimationFrame) requestAnimationFrame(function () { requestAnimationFrame(run); });
            else setTimeout(run, 0);
        };
