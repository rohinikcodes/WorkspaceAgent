const REFRESH_MS = 5000;

const accessStateEl = document.getElementById("access-state");
const currentUserEl = document.getElementById("current-user");
const lastUpdatedEl = document.getElementById("last-updated");
const appNameEl = document.getElementById("app-name");
const appWindowEl = document.getElementById("app-window");
const browserNameEl = document.getElementById("browser-name");
const browserTabEl = document.getElementById("browser-tab");
const browserUrlEl = document.getElementById("browser-url");
const actionMessageEl = document.getElementById("action-message");
const approveBtn = document.getElementById("approve-btn");
const blockBtn = document.getElementById("block-btn");

function setAccessState(state) {
  accessStateEl.textContent = state || "—";
  accessStateEl.className = "badge";
  if (state === "APPROVED") {
    accessStateEl.classList.add("approved");
  } else if (state === "BLOCKED") {
    accessStateEl.classList.add("blocked");
  }
}

function renderStatus(data) {
  setAccessState(data.access_state);
  currentUserEl.textContent = data.current_user || "—";

  const app = data.last_application;
  appNameEl.textContent = app?.application_name || "—";
  appWindowEl.textContent = app?.window_title || "—";

  const browser = data.last_browser;
  browserNameEl.textContent = browser?.browser_name || "—";
  browserTabEl.textContent = browser?.tab_title || "—";
  browserUrlEl.textContent = browser?.url || "—";

  lastUpdatedEl.textContent = new Date().toLocaleTimeString();
}

async function fetchStatus() {
  const response = await fetch("/status");
  if (!response.ok) {
    throw new Error("Failed to load status");
  }
  return response.json();
}

async function refreshStatus() {
  try {
    const data = await fetchStatus();
    renderStatus(data);
  } catch (error) {
    actionMessageEl.textContent = error.message;
  }
}

async function postAction(path) {
  approveBtn.disabled = true;
  blockBtn.disabled = true;
  try {
    const response = await fetch(path, { method: "POST" });
    if (!response.ok) {
      throw new Error(`Request failed (${response.status})`);
    }
    const data = await response.json();
    actionMessageEl.textContent = `Access state is now ${data.access_state}`;
    await refreshStatus();
  } catch (error) {
    actionMessageEl.textContent = error.message;
  } finally {
    approveBtn.disabled = false;
    blockBtn.disabled = false;
  }
}

approveBtn.addEventListener("click", () => postAction("/approve"));
blockBtn.addEventListener("click", () => postAction("/block"));

refreshStatus();
setInterval(refreshStatus, REFRESH_MS);
