# اسأل الموقع — محرك الأسئلة (scripts/qa)

`assets/qa.js` is the engine behind the home-page widget «اسأل الموقع». It replaced the
old keyword matcher (kept here as `scripts/qa/old_engine.js` only for the before/after
measurement) on 18 December 2026.

## How it answers

1. **Parse the question** — product type (شهادة / وديعة / حساب / صندوق), term in months or
   years, bank (official name, English name, or a common alias), amount (Arabic-Indic digits,
   «ألف», «مليون», «ميت ألف»), currency, payout frequency, and the attribute asked about
   (rate, minimum, payout, early redemption, fees, renewal, variable-rate meaning).
2. **Resolve the bank first.** A bank named in the question wins over any country word:
   «بنك مصر» → Banque Misr (bm), «بنك قطر الوطني» → QNB, «الأهلي» → NBE. A bare «مصر» is a
   country, never a bank filter. When a bank is named, **only that bank's products may appear
   in the answer**; if it publishes nothing for the requested term the answer says so plainly
   («لا توجد في بيانات بنك مصر شهادات لمدة سنة») and never substitutes another bank.
3. **Filter the site's own records** (`KNOWLEDGE_BASE.products`, the same array the cards are
   built from) and compute the answer from them.
4. **Rank with the cards' own basis** — `termAvgRate` first, then the rate published for the
   requested tenor, then `headlineRate` (this mirrors `rankRate` in `index.html`; the one
   deliberate difference is that a flat-over-term figure such as KFH «شهادة المستقبل»
   34% over 3 years is ranked at its published annual average 11.33%, not at 34%).
5. **Never invent a number** — anything the sources do not publish is printed as
   «غير متاح في المصدر», and when nothing matches the answer lists the closest products with
   their page and official source links.
6. **Every product answer carries two links**: the product page on the site and the bank's
   official source.

Currencies other than the one currently selected are read from the same files the page uses
(`/data/usd.json`, `/data/fx.json`), fetched on first use and cached.

## It is a conversation, not one answer

- **State across turns**: the last bank, product type, term, amount and the last product shown
  are kept. Follow-ups («والحد الأدنى؟»، «وشروط الاسترداد؟»، «وعلى ٥٠٠ ألف؟»، «وفي بنك مصر؟»،
  «وكمان وديعة؟») are answered about what was just discussed.
- **One clarifying question when a load-bearing part is missing**, instead of guessing:
  «أنهي مدة تهمّك؟» (only when the term actually changes the answer), «أنهي بنك؟» when the same
  product name exists in more than one bank, and «تحب نتكلم عن إيه؟» for a short vague opener.
- **Tappable follow-up chips** (3–4) after each answer, drawn from what that answer makes
  possible: the minimum, the redemption terms, the payout frequency, the same ranking on
  another term, the same ranking for a 500,000 amount.
- Short lines; a product page shows the essentials (rate, term, payout, minimum, redemption,
  one note) and links.

## Question log

Every question is sent to the site's existing GoatCounter counter as an event — no backend,
no cookies, nothing stored on the site:

- `qa/q/<encoded question>` — the question text (title carries the readable Arabic text).
- `qa/ans/<kind>` — how it was answered: `rank`, `list`, `product`, `attr`, `min`, `payout`,
  `redemption`, `fees`, `variable`, `compare`, `diff`, `cbe`, `bestbank`, `funds`,
  `disambiguate`, `clarify`, `unanswered`, `nodata`, `greeting`.

Pull the list from the GoatCounter dashboard (egyptbanks.goatcounter.com) → Pages/Events,
filter by `qa/`. Unanswered questions are the ones under `qa/ans/unanswered`; their text is
under `qa/q/` on the same day.

## Tests

```bash
node scripts/qa/run.mjs          # 66 checks: 40 visitor questions, 16 bank+country cases, 10 multi-turn conversations
node scripts/qa/smoke.mjs        # edge inputs: empty, gibberish, single words, Arabic-Indic digits
```

`scripts/qa/questions.json` holds every question and its check: `answered`, `must` strings,
`onlyBank` (no product from another bank may appear), `kind`, `chips`, and `turns` for a
multi-turn conversation. `last_run.json` is the full text of both engines' answers from the
last run. Each independent question starts from an empty context; only the turns of one
conversation keep state.

## Editing

- Keep the rules here in step with `index.html`: `termParse`/`termMatch`/`termHitRate`/
  `productMinimum` there are mirrored in `rateForTerm`, `matchesTerm`, `durationSpec`,
  `minimumOf` here. If a rule changes on the page, change it here too.
- The widget's markup, CSS and position are unchanged; `qa.js` only fills the log, listens to
  the form, and draws its own suggestion chips.
- The English site does not load the widget (unchanged behaviour).
