// Adapter registry — intentionally empty in the T1.1 skeleton.
// T1.2 (#11) registers one versioned adapter per site here, keyed by the
// site id from CP_SITES. Contract an adapter must implement (read-only):
//
//   {
//     siteId: "glm" | "chatgpt" | "gemini" | "claude",
//     version: "<semver>",              // bumped against UI churn (T1.5, #14)
//     detect(): boolean,                // confirms the expected DOM is present
//     readTranscript(): Event[],        // user's own messages, verbatim (T1.3, #12)
//     readReasoningTrace(): TraceResult // visible thinking blocks, or
//                                       // { capture: "unavailable" } per schema v0.1
//   }
//
// Adapters must never mutate the page, attach page-world listeners, or make
// network calls — the read-only posture is enforced by tests/test_extension.py.
globalThis.CP_ADAPTERS = Object.freeze({});
