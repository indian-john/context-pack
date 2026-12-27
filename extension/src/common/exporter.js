// Exporter version pin (T1.2, #11): the pack's session.exporter must record
// tool + adapter version so UI churn is traceable per exported pack.
// Format: contextpack-extension/<extensionVersion>+<siteId>.<adapterVersion>
// Matches schema v0.1 session.exporter pattern
// ^[a-z0-9][a-z0-9._-]*/[0-9][0-9A-Za-z.+-]*$ (pinned by tests).
globalThis.CP_exporterString = function exporterString(extensionVersion, siteId, adapterVersion) {
  return `contextpack-extension/${extensionVersion}+${siteId}.${adapterVersion}`;
};
