// Shared test helpers: load the extension's classic content scripts into a
// jsdom window, exactly in manifest order, with a minimal chrome stub.
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";

const SRC = new URL("../src/", import.meta.url);

// Must match manifest.json content_scripts[0].js (pinned by tests/test_extension.py).
export const CONTENT_SCRIPTS = [
  "common/sites.js",
  "common/exporter.js",
  "content/normalize.js",
  "content/dom-utils.js",
  "content/virtual-list.js",
  "content/adapters/chatgpt.js",
  "content/adapters/claude.js",
  "content/adapters/gemini.js",
  "content/adapters/glm.js",
  "content/adapters.js",
  "content/bridge.js",
];

export function loadSite({ host, html = "<!doctype html><html><body></body></html>", version = "0.2.0" }) {
  const dom = new JSDOM(html, { url: `https://${host}/`, runScripts: "outside-only" });
  const { window } = dom;
  window.__listeners = [];
  window.chrome = {
    runtime: {
      getManifest: () => ({ version }),
      onMessage: {
        addListener(fn) {
          window.__listeners.push(fn);
        },
      },
    },
  };
  for (const rel of CONTENT_SCRIPTS) {
    window.eval(readFileSync(new URL(rel, SRC), "utf8"));
  }
  return window;
}

export function loadFixture(name, host) {
  const html = readFileSync(new URL(`./fixtures/${name}`, import.meta.url), "utf8");
  return loadSite({ host, html });
}

// Values built inside the jsdom window belong to another realm (different
// Array/Object prototypes), which assert/strict rejects. Events are plain
// JSON data by design, so round-trip them into the test realm for deepEqual.
export function plain(value) {
  return JSON.parse(JSON.stringify(value));
}
