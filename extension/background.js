// 탭의 소식을 이 PC의 dot-whale(127.0.0.1)에 넘긴다. 다른 곳으로는 보내지 않는다.
const WHERE = "http://127.0.0.1:47613/tab";
const agent = navigator.userAgent;
const browser = agent.includes("Edg/") ? "edge" : agent.includes("Whale/") ? "whale" : "chrome";

async function tell(tabId, news) {
  try {
    const reply = await fetch(WHERE, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...news, key: `${browser}-${tabId}` }),
    });
    return reply.ok ? await reply.json() : {};
  } catch {
    return {}; // dot-whale이 꺼져 있다. 다음 소식 때 다시 보낸다
  }
}

chrome.runtime.onMessage.addListener((news, sender) => {
  if (!sender.tab) return;
  tell(sender.tab.id, news).then(async ({ focus }) => {
    if (!focus) return; // 고래를 눌렀을 때만 온다
    await chrome.tabs.update(sender.tab.id, { active: true });
    await chrome.windows.update(sender.tab.windowId, { focused: true });
  }).catch(() => {}); // 그 사이에 탭이 닫혔다
});

chrome.tabs.onRemoved.addListener((tabId) => { tell(tabId, { state: "gone" }); });
