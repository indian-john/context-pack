// Exporter version-pin tests — session.exporter schema pattern (T1.2, #11).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { loadSite } from "./helpers.mjs";

const schema = JSON.parse(
  readFileSync(new URL("../../schema/pack-v0.1.schema.json", import.meta.url), "utf8"),
);
const EXPORTER_PATTERN = new RegExp(schema.properties.session.properties.exporter.pattern);

const w = loadSite({ host: "chat.z.ai" });

test("exporter string matches the schema v0.1 session.exporter pattern", () => {
  const value = w.CP_exporterString("0.2.0", "glm", "0.1.0");
  assert.equal(value, "contextpack-extension/0.2.0+glm.0.1.0");
  assert.match(value, EXPORTER_PATTERN);
});

test("every site adapter produces a schema-valid exporter pin", () => {
  for (const [siteId, adapter] of Object.entries(w.CP_ADAPTERS)) {
    const value = w.CP_exporterString("0.2.0", siteId, adapter.version);
    assert.match(value, EXPORTER_PATTERN, `${siteId}: ${value}`);
    assert.ok(value.includes(`+${siteId}.${adapter.version}`));
  }
});
