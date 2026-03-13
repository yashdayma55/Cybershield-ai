# CyberShield AI - Browser Extension

Real-time security monitoring. Alerts you when you're about to do something risky.

## What it monitors

- **Page navigation** – Checks each page you visit for phishing/suspicious URLs
- **External link clicks** – Validates links before you navigate (blocks high-risk)
- **Form submissions** – Intercepts login and payment forms, blocks risky submissions

## Setup

1. **Start CyberShield API** (required):

   ```powershell
   cd "D:\python_files\CyberShield ai"
   .\venv\Scripts\Activate.ps1
   python -m uvicorn cybershield.api.main:app --reload
   ```

2. **Load the extension in Chrome**:

   - Open `chrome://extensions/`
   - Enable "Developer mode"
   - Click "Load unpacked"
   - Select the `extension` folder

3. **Verify connection**:

   - Click the CyberShield icon
   - Ensure API URL is `http://127.0.0.1:8000`
   - Click "Check connection" – should show "✓ Connected"

## Usage

- The extension runs automatically when the API is running.
- Red toasts appear when a risky action is detected.
- Use the popup to enable/disable monitoring or change the API URL.
