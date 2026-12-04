        // 5 Dec 2026: wider tier-band parsing. The calculator used to fall back to the headline (maximum) rate
        // whenever a tier label was not in the "من X إلى Y" form, which overstated the return on tiered accounts
        // (QNB، SCB وغيرها). These overrides recognise the other label forms the banks actually publish, so the
        // calculator picks the band the amount falls in instead of the top rate.
        bandNorm = function (s) {
            return String(s == null ? "" : s).replace(/آلاف/g, "ألف").replace(/ملايين/g, "مليون")
                .replace(/مليوناً|مليونًا|مليونا/g, "مليون").replace(/ألفاً|ألفًا|ألفا/g, "ألف")
                .replace(/مليونين|مليونان/g, "2 مليون").replace(/ألفين|ألفان/g, "2 ألف")
                .replace(/مليار/g, "1000 مليون");
        };
        amtNum = function (s) {
            s = bandNorm(s).trim();
            const m = s.match(/^([\d.,]+)?\s*(مليون|ألف)?/);
            if (!m || (!m[1] && !m[2])) return null;
            let n = m[1] ? parseFloat(m[1].replace(/,/g, "")) : 1;
            if (!Number.isFinite(n)) return null;
            if (m[2] === "ألف") n *= 1e3; else if (m[2]) n *= 1e6;
            return n;
        };
        bandRange = function (label) {
            let l = bandNorm(label).trim(), m;
            const N = "([\\d.,]+(?:\\s*(?:مليون|ألف)(?![ء-ي]))?|مليون(?![ء-ي])|ألف(?![ء-ي]))";
            const K = "(?:جم|جنيه|دولار|\\$)?";
            if ((m = l.match(new RegExp("شريحة\\s+" + N)))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            l = l.replace(/^[^:]{2,28}:\s*/, "").trim();
            const parts = l.split(" — ").map(x => x.trim()).filter(Boolean);
            for (const part of parts) { const r = bandFromText(part, N, K); if (r) return r; }
            return null;
        };
        bandFromText = function (l, N, K) {
            let m;
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s+(?:إلى|حتى)\\s+(أقل من\\s+)?" + N)))) {
                const lo = amtNum(m[1]), hi = amtNum(m[3]);
                return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: true, hiIn: !m[2] };
            }
            if ((m = l.match(new RegExp("^(?:فوق|أكثر من|زيادة عن)\\s+" + N + "\\s+حتى\\s+" + N)))) {
                const lo = amtNum(m[1]), hi = amtNum(m[2]);
                return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: false, hiIn: true };
            }
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "\\s*فأكثر")))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            if ((m = l.match(new RegExp("^" + N + "\\s*" + K + "\\s*فأكثر")))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            if ((m = l.match(new RegExp("^(?:فوق|أكثر من|زيادة عن)\\s+" + N)))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: false, hiIn: false, open: true };
            }
            if ((m = l.match(new RegExp("^(?:أقل من|حتى|لغاية)\\s+" + N)))) {
                const hi = amtNum(m[1]);
                return hi === null ? null : { lo: 0, hi: hi, loIn: true, hiIn: true };
            }
            if ((m = l.match(new RegExp("^" + N + "\\s*" + K + "\\s*[-–]\\s*" + N)))) {
                const lo = amtNum(m[1]), hi = amtNum(m[2]);
                return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: true, hiIn: true };
            }
            if ((m = l.match(new RegExp("^" + N + "\\s*" + K + "\\s*حتى\\s+(?:أقل من\\s+)?" + N)))) {
                const lo = amtNum(m[1]), hi = amtNum(m[2]);
                return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: true, hiIn: !/أقل من/.test(l) };
            }
            if ((m = l.match(new RegExp("^من\\s+" + N + "\\s*" + K + "$")))) {
                const lo = amtNum(m[1]);
                return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true };
            }
            return null;
        };
