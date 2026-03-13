/**
 * CyberShield AI - Content Script
 * Monitors page activity and intercepts risky actions.
 */

(function () {
  const API_CHECK_TIMEOUT_MS = 3000;
  let enabled = true;

  chrome.storage.local.get({ enabled: true }, (r) => { enabled = r.enabled; });

  function showToast(message, isError = true) {
    const existing = document.getElementById('cybershield-toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.id = 'cybershield-toast';
    toast.innerHTML = `
      <div style="
        position: fixed; top: 16px; right: 16px; z-index: 2147483647;
        max-width: 360px; padding: 16px 20px;
        background: ${isError ? '#dc2626' : '#059669'};
        color: white; border-radius: 8px; font-family: system-ui, sans-serif;
        font-size: 14px; box-shadow: 0 4px 12px rgba(0,0,0,0.3);
      ">
        <strong>🛡️ CyberShield AI</strong><br>
        ${message.replace(/</g, '&lt;').replace(/>/g, '&gt;')}
      </div>
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 8000);
  }

  async function checkAndMaybeBlock(url, activityType, pageTitle) {
    if (!enabled) return { blocked: false };
    try {
      const result = await new Promise((resolve, reject) => {
        const t = setTimeout(() => reject(new Error('Timeout')), API_CHECK_TIMEOUT_MS);
        chrome.runtime.sendMessage(
          { type: 'CHECK_URL', url, activityType, pageTitle },
          (r) => { clearTimeout(t); chrome.runtime.lastError ? reject(new Error(chrome.runtime.lastError.message)) : resolve(r); }
        );
      });
      if (result && result.alert) showToast(result.message, !result.safe);
      // Block only on high risk; allow medium (warned) and when API is down
      const shouldBlock = result && !result.safe && result.risk_level === 'high';
      return { blocked: !!shouldBlock };
    } catch (err) {
      console.warn('[CyberShield] Check failed:', err);
      return { blocked: false };
    }
  }

  // Check current page on load
  (async () => {
    const url = window.location.href;
    const title = document.title;
    const { blocked } = await checkAndMaybeBlock(url, 'navigation', title);
  })();

  // Intercept external link clicks - only block high-risk; same-site links pass through
  document.addEventListener('click', async (e) => {
    const a = e.target.closest('a[href]');
    if (!a || !a.href || a.href.startsWith('javascript:') || a.href.startsWith('#')) return;

    const href = a.href;
    try {
      const targetOrigin = new URL(href).origin;
      const currentOrigin = window.location.origin;
      if (targetOrigin === currentOrigin && !a.target) return;
    } catch (_) { return; }

    e.preventDefault();
    e.stopPropagation();
    const result = await checkAndMaybeBlock(href, 'link_click', document.title);
    if (!result.blocked) window.location.href = href;
  }, true);

  // Intercept form submissions (especially login/payment forms)
  document.addEventListener('submit', async (e) => {
    const form = e.target;
    const hasPassword = form.querySelector('input[type="password"]');
    const hasPayment = /card|payment|ccv|cvv|credit/i.test(form.innerHTML);
    if (!hasPassword && !hasPayment) return;

    e.preventDefault();
    e.stopPropagation();
    const activityType = hasPayment ? 'payment_form' : 'password_submit';
    const result = await checkAndMaybeBlock(window.location.href, activityType, document.title);
    if (!result.blocked) form.submit();
  }, true);

  // Listen for enable/disable from popup
  chrome.runtime.onMessage.addListener((msg) => {
    if (msg.type === 'SET_ENABLED') enabled = msg.enabled;
  });
})();
