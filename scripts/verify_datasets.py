from __future__ import annotations

import json
from datetime import datetime, UTC
from pathlib import Path

import requests
import yaml


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "datasets.yml"
OUT_JSON = ROOT / "outputs" / "dataset_audit.json"
OUT_MD = ROOT / "outputs" / "dataset_audit.md"


def load_manifest() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def check_xm_api(name: str, item: dict) -> dict:
    url = item["sample_url"]
    body = item["sample_body"]
    headers = {"User-Agent": "enso-hydro-colombia/0.1 (+local audit)"}
    result = {
        "name": name,
        "provider": item.get("provider"),
        "category": item.get("category"),
        "url": url,
        "ok": False,
        "method": "POST",
    }

    try:
        response = requests.post(
            url,
            json=body,
            headers=headers,
            timeout=(5, 20),
            allow_redirects=True,
        )
        payload = response.json() if response.ok else {}
        result.update(
            {
                "ok": response.ok,
                "status_code": response.status_code,
                "final_url": response.url,
                "content_type": response.headers.get("content-type"),
                "items_count": len(payload.get("Items", [])) if isinstance(payload, dict) else None,
            }
        )
    except (requests.RequestException, ValueError) as exc:
        result.update(
            {
                "status_code": None,
                "error": str(exc),
            }
        )

    return result


def check_url(name: str, item: dict) -> dict:
    url = item["sample_url"]
    headers = {"User-Agent": "enso-hydro-colombia/0.1 (+local audit)"}
    result = {
        "name": name,
        "provider": item.get("provider"),
        "category": item.get("category"),
        "url": url,
        "ok": False,
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=(5, 8),
            allow_redirects=True,
            stream=True,
        )
        result.update(
            {
                "ok": response.ok,
                "status_code": response.status_code,
                "final_url": response.url,
                "content_type": response.headers.get("content-type"),
                "content_length": response.headers.get("content-length"),
            }
        )
        response.close()
    except requests.RequestException as exc:
        result.update(
            {
                "status_code": None,
                "error": str(exc),
            }
        )

    return result


def render_markdown(results: list[dict], created_at: str) -> str:
    lines = [
        "# Dataset Audit",
        "",
        f"Generated at `{created_at}`.",
        "",
        "| Dataset | Category | Status | HTTP | URL |",
        "|---|---|---|---|---|",
    ]

    for row in results:
        status = "ok" if row["ok"] else "fail"
        code = row.get("status_code", "")
        lines.append(
            f"| `{row['name']}` | `{row.get('category', '')}` | `{status}` | `{code}` | {row['url']} |"
        )

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- This is a lightweight accessibility audit, not a full schema or coverage audit.",
            "- Socrata endpoints are checked with small `?$limit=5` reads to avoid heavy downloads.",
            "- Climate/resource pages are only checked for HTTP reachability here; full download parsers still need to be implemented.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    manifest = load_manifest()
    created_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    results = []
    for name, item in manifest["datasets"].items():
        if item.get("access") == "xm_api":
            results.append(check_xm_api(name, item))
        else:
            results.append(check_url(name, item))

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    payload = {"created_at": created_at, "results": results}
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    OUT_MD.write_text(render_markdown(results, created_at), encoding="utf-8")

    ok_count = sum(1 for row in results if row["ok"])
    print(f"Audited {len(results)} dataset endpoints. {ok_count} returned HTTP success.")
    print(f"Wrote {OUT_JSON}")
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
