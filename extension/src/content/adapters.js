// Adapter registry (T1.2, #11): one versioned adapter per site, keyed by the
// site id from CP_SITES. Adapter definitions live in adapters/<site>.js and
// register themselves on CP_ADAPTER_DEFS; this file freezes the registry.
//
// Contract (read-only):
//   {
//     siteId: "glm" | "chatgpt" | "gemini" | "claude",
//     version: "<semver>",               // bump on any selector change; pinned
//                                        // into session.exporter per pack
//     selectors_pinned: "<date>",        // when the selector table was verified
//     selector_strategy: "testid-pinned" | "custom-element-pinned" | "heuristic",
//     detect(): boolean,                 // false => UI drift; extraction gated
//     readTranscript(): Event[],         // normalized transcript_event[] (schema v0.1)
//     readReasoningTrace(): TraceResult, // { capture: "dom-panel", form: "raw", events }
//                                        // or { capture: "unavailable", notes }
//     enumerateSidebar?(): Promise<[]>,  // optional; GLM virtual list (§10.2)
//   }
//
// Adapters must never mutate page content, attach page-world listeners, or
// make network calls. Transient scroll navigation (virtual-list enumeration)
// must restore position. Enforced by tests/test_extension.py + Node tests.
globalThis.CP_ADAPTERS = Object.freeze({ ...globalThis.CP_ADAPTER_DEFS });
