document.getElementById('switch').addEventListener('click', async () => {
  const el = document.getElementById('switch');
  const enabled = !el.classList.contains('on');
  el.classList.toggle('on', enabled);
  await chrome.storage.local.set({ enabled });
  // Notify content scripts
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab?.id) chrome.tabs.sendMessage(tab.id, { type: 'SET_ENABLED', enabled }).catch(() => {});
});

document.getElementById('checkBtn').addEventListener('click', async () => {
  const apiUrl = document.getElementById('apiUrl').value.trim().replace(/\/$/, '') || 'http://127.0.0.1:8000';
  const status = document.getElementById('status');
  status.textContent = 'Checking...';
  status.classList.remove('ok');
  try {
    const res = await fetch(apiUrl + '/health');
    const data = await res.json();
    status.textContent = res.ok ? '✓ Connected' : 'API error: ' + (data.detail || res.status);
    status.classList.toggle('ok', res.ok);
  } catch (err) {
    status.textContent = '✗ Cannot reach API. Run: python -m uvicorn cybershield.api.main:app --reload';
  }
});

(async () => {
  const { apiUrl, enabled } = await chrome.storage.local.get({ apiUrl: 'http://127.0.0.1:8000', enabled: true });
  document.getElementById('apiUrl').value = apiUrl;
  document.getElementById('switch').classList.toggle('on', enabled);
})();

document.getElementById('apiUrl').addEventListener('blur', async () => {
  const v = document.getElementById('apiUrl').value.trim().replace(/\/$/, '');
  if (v) await chrome.storage.local.set({ apiUrl: v });
});
