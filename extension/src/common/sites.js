// Single source of truth for the four target sites (T1.1).
// Classic script: loaded first in the content-script bundle and via <script>
// in popup/options pages, so every context shares one site table.
// Hostnames here must stay in sync with manifest.json content_scripts.matches
// (enforced by tests/test_extension.py).
globalThis.CP_SITES = Object.freeze({
  "chat.z.ai": Object.freeze({ id: "glm", name: "GLM chat" }),
  "chatgpt.com": Object.freeze({ id: "chatgpt", name: "ChatGPT" }),
  "gemini.google.com": Object.freeze({ id: "gemini", name: "Gemini" }),
  "claude.ai": Object.freeze({ id: "claude", name: "Claude" }),
});
