// Service worker: talks to the ReviewShield API on behalf of the popup and content script.
const DEFAULTS = { apiUrl: "http://localhost:5000", apiKey: "", autoScan: true };

async function getSettings() {
  return { ...DEFAULTS, ...(await chrome.storage.sync.get(DEFAULTS)) };
}

async function callApi(path, body) {
  const { apiUrl, apiKey } = await getSettings();
  const headers = { "Content-Type": "application/json" };
  if (apiKey) headers["X-API-Key"] = apiKey;
  const res = await fetch(apiUrl.replace(/\/+$/, "") + path, {
    method: body ? "POST" : "GET",
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `API error ${res.status}`);
  return data;
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  const handlers = {
    PREDICT_BATCH: () => callApi("/predict/batch", { reviews: msg.reviews }),
    PREDICT_ONE: () => callApi("/predict", { text: msg.text }),
    HEALTH: () => callApi("/health"),
  };
  const handler = handlers[msg.type];
  if (!handler) return false;
  handler()
    .then((data) => sendResponse({ ok: true, data }))
    .catch((err) => sendResponse({ ok: false, error: err.message }));
  return true; // keep the channel open for the async response
});

// Right-click any selected text -> check it, on any website.
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "reviewshield-check",
    title: "Check selected text with ReviewShield",
    contexts: ["selection"],
  });
  chrome.storage.sync.get(DEFAULTS).then((s) => chrome.storage.sync.set(s));
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== "reviewshield-check" || !tab?.id) return;
  let payload;
  try {
    const result = await callApi("/predict", { text: info.selectionText });
    payload = { type: "SHOW_TOAST", result };
  } catch (err) {
    payload = { type: "SHOW_TOAST", error: err.message };
  }
  chrome.tabs.sendMessage(tab.id, payload).catch(() => {});
});
