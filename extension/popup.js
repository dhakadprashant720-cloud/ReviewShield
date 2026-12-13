const $ = (id) => document.getElementById(id);
const send = (msg) => chrome.runtime.sendMessage(msg);

async function activeTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab;
}

function render(s) {
  $("total").textContent = s.total ?? 0;
  $("fake").textContent = s.fake ?? 0;
  $("genuine").textContent = s.genuine ?? 0;
  $("msg").textContent = s.error ? `⚠ ${s.error}` : s.total ? `${Math.round((s.fake / s.total) * 100)}% of scanned reviews look fake.` : "";
}

async function tabMessage(type) {
  const tab = await activeTab();
  try {
    return await chrome.tabs.sendMessage(tab.id, { type });
  } catch {
    return null; // content script not running on this page
  }
}

async function checkHealth() {
  const res = await send({ type: "HEALTH" });
  $("status").className = "dot " + (res?.ok ? "up" : "down");
  $("status").title = res?.ok ? "API reachable" : "API unreachable — check Settings";
}

async function loadSettings() {
  const s = await chrome.storage.sync.get({ apiUrl: "http://localhost:5000", apiKey: "", autoScan: true });
  $("apiUrl").value = s.apiUrl;
  $("apiKey").value = s.apiKey;
  $("autoScan").checked = s.autoScan;
}

$("scan").addEventListener("click", async () => {
  $("scan").disabled = true;
  $("scan").textContent = "Scanning…";
  const s = await tabMessage("SCAN_PAGE");
  if (s) render(s);
  else $("msg").textContent = "This page isn't supported. Use the box below or right-click selected text.";
  $("scan").disabled = false;
  $("scan").textContent = "Scan this page";
});

$("check").addEventListener("click", async () => {
  const text = $("text").value.trim();
  if (!text) return;
  $("check").disabled = true;
  const res = await send({ type: "PREDICT_ONE", text });
  $("check").disabled = false;
  const out = $("result");
  if (!res?.ok) { out.className = "result bad"; out.textContent = res?.error || "Request failed"; return; }
  const r = res.data;
  out.className = "result " + (r.is_fake ? "bad" : "good");
  out.textContent = (r.is_fake ? "⚠ Likely fake" : "✓ Looks genuine") + ` (fake score ${Math.round(r.fake_score * 100)}%)`;
});

$("save").addEventListener("click", async () => {
  const apiUrl = $("apiUrl").value.trim().replace(/\/+$/, "");
  try {
    const origin = new URL(apiUrl).origin + "/*";
    if (!apiUrl.startsWith("http://localhost") && !apiUrl.startsWith("http://127.0.0.1")) {
      const granted = await chrome.permissions.request({ origins: [origin] });
      if (!granted) { $("msg").textContent = "Permission to reach that server was denied."; return; }
    }
  } catch { $("msg").textContent = "Enter a valid URL."; return; }
  await chrome.storage.sync.set({ apiUrl, apiKey: $("apiKey").value, autoScan: $("autoScan").checked });
  $("msg").textContent = "Settings saved.";
  checkHealth();
});

(async () => {
  await loadSettings();
  checkHealth();
  const s = await tabMessage("GET_SUMMARY");
  if (s) render(s);
})();
