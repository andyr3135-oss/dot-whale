// 답하는 중인지는 "중지" 단추가 있는지로만 안다. 대화 내용은 읽지 않는다.
// 사이트가 화면을 바꿔 고래가 늘 "쉬는 중"이면 STOP이나 WORDS를 고친다.
const site = location.hostname === "claude.ai" ? "claude" : "chatgpt";
const STOP = {
  chatgpt: '[data-testid="stop-button"]',
  claude: '[data-is-streaming="true"]',
}[site];
// 단추의 이름 전체가 "중지"라는 뜻일 때만 맞다고 본다. 대화 제목이 들어간 단추에 걸리지 않게 하기 위해서다.
const WORDS = [
  /^(stop|interrupt)( (the )?(response|responding|streaming|generating|generation|answering|claude|task|agent|session|research|run))?$/i,
  /^((claude|클로드|응답|답변|대답|스트리밍|생성|작업|실행|세션|연구|리서치)(을|를|의)?\s*){0,2}(중지|중단|정지|멈추기|멈춤)(하기)?$/i,
];
const SETTLE = 1500; // 밀리초. 단추가 잠깐 사라졌다 나타나는 것을 끝난 것으로 보지 않는다

let state = "idle", ending = 0, queued = false, last = "";

function stops(button) {
  if (button.disabled || button.getAttribute("aria-disabled") === "true") return false; // 늘 있지만 쉴 때는 꺼진 단추
  if (/(^|-)stop(-|$)/i.test(button.dataset.testid || "")) return true;
  return [button.getAttribute("aria-label"), button.title, button.textContent]
    .some((name) => name && name.length < 40 && WORDS.some((words) => words.test(name.replace(/\s*\(.*\)$/, "").trim())));
}

const working = () => Boolean(document.querySelector(STOP)) ||
  [...document.querySelectorAll('button, [role="button"]')].some(stops);

function title() {
  const words = document.title.replace(/\s*[-|\\/]\s*(Claude|ChatGPT)\s*$/i, "").trim();
  return /^(claude|chatgpt)?$/i.test(words) ? "" : words.slice(0, 80);
}

function send(news) {
  try {
    chrome.runtime.sendMessage(news).catch(() => {});
  } catch {
    clearInterval(beat); // 확장 프로그램이 새로 고쳐졌다. 이 탭은 새로 고침해야 다시 이어진다
    watcher.disconnect();
  }
}

function report(always) {
  const news = { site, state, title: title(), talk: location.pathname };
  const now = JSON.stringify(news);
  if (always || now !== last) send(news);
  last = now;
}

function look() {
  if (working()) {
    clearTimeout(ending);
    ending = 0;
    state = "busy";
  } else if (state === "busy" && !ending) {
    ending = setTimeout(() => {
      ending = 0;
      if (!working()) state = "idle";
      report();
    }, SETTLE);
  }
}

// 가려진 탭의 시계는 느려지지만 화면이 바뀐 소식은 바로 온다. 글자마다 보지 않게 0.3초에 한 번으로 묶는다.
const watcher = new MutationObserver(() => {
  if (queued) return;
  queued = true;
  setTimeout(() => { queued = false; look(); report(); }, 300);
});
watcher.observe(document.documentElement, {
  childList: true, subtree: true, attributes: true,
  attributeFilter: ["data-testid", "aria-label", "data-is-streaming", "title", "disabled", "aria-disabled"],
});
const beat = setInterval(() => { look(); report(true); }, 2000);
addEventListener("pagehide", () => send({ state: "gone" }));
look();
report(true);
