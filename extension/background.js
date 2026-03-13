/**
 * CyberShield AI - Background Service Worker
 * Handles API communication for URL/activity checks.
 */

const DEFAULT_API_URL = 'http://127.0.0.1:8000';

async function getApiUrl() {
  const { apiUrl } = await chrome.storage.local.get({ apiUrl: DEFAULT_API_URL });
  return apiUrl.replace(/\/$/, '');
}

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === 'CHECK_URL') {
    checkUrl(request.url, request.activityType, request.pageTitle)
      .then(sendResponse)
      .catch(err => sendResponse({ safe: false, risk_level: 'high', message: 'Check failed: ' + err.message, alert: true }));
    return true; // Keep channel open for async response
  }
});

async function checkUrl(url, activityType = 'navigation', pageTitle = null) {
  const apiUrl = await getApiUrl();
  const res = await fetch(`${apiUrl}/extension/check`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, activity_type: activityType, page_title: pageTitle })
  });
  if (!res.ok) throw new Error('API not reachable. Is CyberShield running on ' + apiUrl + '?');
  return res.json();
}
