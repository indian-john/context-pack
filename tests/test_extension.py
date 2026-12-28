"""Extension skeleton tests — manifest + read-only posture (issue #10 acceptance).

Pins the T1.1 invariants so adapter work (#11) cannot silently widen the
permission surface or break the zero-network / read-only posture.
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "extension"
MANIFEST = json.loads((EXT / "manifest.json").read_text(encoding="utf-8"))

TARGET_MATCHES = {
    "https://chat.z.ai/*",
    "https://chatgpt.com/*",
    "https://gemini.google.com/*",
    "https://claude.ai/*",
}

NETWORK_TOKENS = (
    "fetch(",
    "XMLHttpRequest",
    "WebSocket",
    "EventSource",
    "sendBeacon",
    "importScripts(",
    "http://",
    "https://",
)

DOM_MUTATION_TOKENS = (
    "innerHTML",
    "outerHTML",
    "insertAdjacentHTML",
    "document.write",
    "appendChild",
    "removeChild",
    "replaceChild",
    "setAttribute",
    "removeAttribute",
    "dispatchEvent",
    "document.addEventListener",
    "window.addEventListener",
    "localStorage",
    "sessionStorage",
)


def extension_files(*suffixes):
    return sorted(
        p
        for p in EXT.rglob("*")
        if p.suffix in suffixes and "node_modules" not in p.parts
    )


def test_manifest_version_and_identity():
    assert MANIFEST["manifest_version"] == 3
    assert MANIFEST["name"] == "Context Pack"
    assert re.fullmatch(r"\d+\.\d+\.\d+", MANIFEST["version"])


def test_loads_on_exactly_the_four_target_sites():
    entries = MANIFEST["content_scripts"]
    assert len(entries) == 1
    assert set(entries[0]["matches"]) == TARGET_MATCHES
    assert entries[0]["run_at"] == "document_idle"
    assert entries[0]["all_frames"] is False


def test_permissions_minimized():
    assert MANIFEST["permissions"] == ["storage"]
    for widened in ("host_permissions", "optional_permissions", "optional_host_permissions"):
        assert widened not in MANIFEST, f"{widened} widens the skeleton posture"


def test_csp_blocks_remote_code():
    csp = MANIFEST["content_security_policy"]["extension_pages"]
    assert "script-src 'self'" in csp
    assert "object-src 'self'" in csp
    assert "unsafe-eval" not in csp
    assert "http" not in csp


def test_referenced_files_exist():
    referenced = [
        MANIFEST["background"]["service_worker"],
        MANIFEST["action"]["default_popup"],
        MANIFEST["options_page"],
        *MANIFEST["content_scripts"][0]["js"],
    ]
    for rel in referenced:
        assert (EXT / rel).is_file(), f"missing manifest-referenced file: {rel}"


def test_site_table_matches_manifest():
    sites_js = (EXT / "src/common/sites.js").read_text(encoding="utf-8")
    hosts = set(re.findall(r'"([a-z0-9.-]+)":\s*Object\.freeze', sites_js))
    expected = {m.removeprefix("https://").removesuffix("/*") for m in TARGET_MATCHES}
    assert hosts == expected


ADAPTER_SITES = ("chatgpt", "claude", "gemini", "glm")


def test_registry_registers_four_versioned_adapters():
    for site in ADAPTER_SITES:
        text = (EXT / f"src/content/adapters/{site}.js").read_text(encoding="utf-8")
        assert f'siteId: "{site}"' in text, f"{site}: siteId must match registry key"
        assert re.search(r'version: "\d+\.\d+\.\d+"', text), f"{site}: semver version pin required"
        assert re.search(r'selectors_pinned: "\d{4}-\d{2}-\d{2}"', text), f"{site}: selector pin date required"
    registry = (EXT / "src/content/adapters.js").read_text(encoding="utf-8")
    assert "CP_ADAPTER_DEFS" in registry
    assert "Object.freeze" in registry


def test_content_script_order_matches_test_loader():
    js = MANIFEST["content_scripts"][0]["js"]
    helpers = (EXT / "tests/helpers.mjs").read_text(encoding="utf-8")
    loader = re.findall(r'"((?:common|content)/[a-z/.-]+\.js)"', helpers)
    assert js == [f"src/{rel}" for rel in loader], "manifest js order must match the Node test loader"
    assert js[0] == "src/common/sites.js"
    assert js.index("src/content/adapters.js") < js.index("src/content/bridge.js")


def test_zero_network_anywhere_in_extension_code():
    for path in extension_files(".js", ".html", ".css"):
        text = path.read_text(encoding="utf-8")
        for token in NETWORK_TOKENS:
            assert token not in text, f"{path.relative_to(EXT)}: network token {token!r}"


def test_content_scripts_are_read_only():
    for rel in MANIFEST["content_scripts"][0]["js"]:
        text = (EXT / rel).read_text(encoding="utf-8")
        for token in DOM_MUTATION_TOKENS:
            assert token not in text, f"{rel}: DOM-mutation token {token!r}"


class ButtonAndSelectParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = {}
        self.selects = {}
        self._select = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "button" and "id" in attrs:
            self.buttons[attrs["id"]] = attrs
        elif tag == "select" and "id" in attrs:
            self._select = attrs["id"]
            self.selects[self._select] = []
        elif tag == "option" and self._select is not None:
            self.selects[self._select].append(attrs.get("value"))

    def handle_endtag(self, tag):
        if tag == "select":
            self._select = None


def parse_page(rel):
    parser = ButtonAndSelectParser()
    parser.feed((EXT / rel).read_text(encoding="utf-8"))
    return parser


def test_popup_actions_disabled_until_adapters_land():
    page = parse_page(MANIFEST["action"]["default_popup"])
    for button_id in ("export-session", "inject-handoff"):
        assert button_id in page.buttons, f"popup missing {button_id}"
        assert "disabled" in page.buttons[button_id], f"{button_id} must stay disabled in T1.1"


def test_options_redaction_levels_match_schema_enum():
    schema = json.loads((ROOT / "schema/pack-v0.1.schema.json").read_text(encoding="utf-8"))
    levels = schema["properties"]["redaction"]["properties"]["level"]["enum"]
    page = parse_page(MANIFEST["options_page"])
    assert page.selects["redaction-level"] == levels
