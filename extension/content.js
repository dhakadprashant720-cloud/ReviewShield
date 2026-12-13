// Finds reviews on the page, scores them through the background worker, and adds a badge to each.
// Site selectors live in one place (SITES) so they are easy to update when a site changes its markup.
(() => {
  if (window.__reviewShieldLoaded) return;
  window.__reviewShieldLoaded = true;

  const SITES = [
    { host: /amazon\./, selectors: ['[data-hook="review-body"]'] },
    { host: /flipkart\./, selectors: ["div.ZmyHeo", "div.t-ZTKy", 'div[class*="review"] div[class*="text"]'] },
  ];
  const GENERIC = ['[itemprop="reviewBody"]', ".review-text", ".review-body"];
  const MIN_CHARS = 20;
  const BATCH = 50;

  const state = { total: 0, fake: 0, genuine: 0, scanning: false };
  const seen = new WeakSet();

  const send = (msg) => chrome.runtime.sendMessage(msg);

  function selectorsForPage() {
    const site = SITES.find((s) => s.host.test(location.hostname));
    return [...(site ? site.selectors : []), ...GENERIC].join(",");
  }

  function reviewText(el) {
    return el.innerText.replace(/read more/gi, "").replace(/\s+/g, " ").trim().slice(0, 5000);
  }

  function findReviews() {
    return [...document.querySelectorAll(selectorsForPage())]
      .filter((el) => !seen.has(el) && !el.querySelector("[data-reviewshield]"))
      .map((el) => ({ el, text: reviewText(el) }))
      .filter((r) => r.text.length >= MIN_CHARS);
  }

  function addBadge(el, result) {
    const badge = document.createElement("span");
    badge.dataset.reviewshield = "1";
    badge.className = "rs-badge " + (result.is_fake ? "rs-fake" : "rs-genuine");
    const pct = Math.round((result.is_fake ? result.fake_score : 1 - result.fake_score) * 100);
    badge.textContent = result.is_fake ? `⚠ Likely fake · ${pct}%` : `✓ Looks genuine · ${pct}%`;
    badge.title = "ReviewShield ML estimate. Not a guarantee.";
    el.prepend(badge);
    el.classList.toggle("rs-outline-fake", result.is_fake);
  }

  async function scan() {
    if (state.scanning) return state;
    state.scanning = true;
    try {
      const found = findReviews();
      for (let i = 0; i < found.length; i += BATCH) {
        const chunk = found.slice(i, i + BATCH);
        const res = await send({ type: "PREDICT_BATCH", reviews: chunk.map((r) => r.text) });
        if (!res?.ok) throw new Error(res?.error || "No response from extension");
        res.data.results.forEach((result, idx) => {
          const { el } = chunk[idx];
          seen.add(el);
          addBadge(el, result);
          state.total++;
          result.is_fake ? state.fake++ : state.genuine++;
        });
      }
      state.error = null;
    } catch (err) {
      state.error = err.message;
    } finally {
      state.scanning = false;
    }
    return state;
  }

  function toast(text, kind) {
    document.querySelector(".rs-toast")?.remove();
    const t = document.createElement("div");
    t.className = `rs-toast ${kind || ""}`;
    t.textContent = text;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 6000);
  }

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (msg.type === "SCAN_PAGE") {
      scan().then((s) => sendResponse({ ...s }));
      return true;
    }
    if (msg.type === "GET_SUMMARY") {
      sendResponse({ ...state });
    } else if (msg.type === "SHOW_TOAST") {
      if (msg.error) return toast(`ReviewShield: ${msg.error}`, "rs-fake");
      const r = msg.result;
      toast(
        r.is_fake ? `⚠ Likely fake (score ${Math.round(r.fake_score * 100)}%)` : `✓ Looks genuine (score ${Math.round(r.fake_score * 100)}%)`,
        r.is_fake ? "rs-fake" : "rs-genuine"
      );
    }
  });

  // Auto-scan, and re-scan when more reviews are loaded (pagination / infinite scroll).
  chrome.storage.sync.get({ autoScan: true }).then(({ autoScan }) => {
    if (!autoScan) return;
    scan();
    let timer;
    new MutationObserver(() => {
      clearTimeout(timer);
      timer = setTimeout(scan, 1200);
    }).observe(document.body, { childList: true, subtree: true });
  });
})();
