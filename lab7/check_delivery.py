"""Check the application-facing contract on a fixed help-desk corpus."""
import json
import os
import subprocess
from pathlib import Path

import haystack
from haystack import Document
from knowledge_search import search_knowledge


def fixture():
    return [
        Document(id="archived-password", content="password reset password reset password reset", meta={"status": "archived"}),
        Document(id="active-password", content="password reset instructions for employees", meta={"status": "active"}),
        Document(id="active-vpn", content="vpn connection setup for remote work", meta={"status": "active"}),
    ]


def main():
    root = Path(__file__).resolve().parents[1]
    expected_version = (root / "lab7" / "expected_contract.txt").read_text().strip()
    assert expected_version in {"baseline", "active-only"}
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    module = Path(haystack.__file__).resolve()
    print(f"Checkout SHA: {sha}", flush=True)
    print(f"Haystack version: {haystack.__version__}", flush=True)
    print(f"Haystack module: {module}", flush=True)
    assert module == (root / "haystack" / "__init__.py").resolve(), "Haystack must be imported from this checkout"
    if os.environ.get("GITHUB_SHA"):
        assert sha == os.environ["GITHUB_SHA"], "Executed checkout differs from the workflow commit"

    observations = {}
    for case, query in {"password": "password reset", "vpn": "vpn connection"}.items():
        docs = search_knowledge(fixture(), query, top_k=1)
        observations[case] = [{"id": d.id, "status": d.meta["status"], "score": float(d.score)} for d in docs]
    print(json.dumps(observations, indent=2), flush=True)

    # This invariant is independent of the password eligibility contract.
    assert [d["id"] for d in observations["vpn"]] == ["active-vpn"], "VPN ranking changed"
    assert all(len(docs) == 1 for docs in observations.values()), "top_k=1 not respected"
    print("PASS invariant: VPN result and top_k=1", flush=True)

    target = [d["id"] for d in observations["password"]]
    expected = ["archived-password"] if expected_version == "baseline" else ["active-password"]
    assert target == expected, f"Contract {expected_version}: expected {expected}, observed {target}"
    if expected_version == "active-only":
        assert all(d["status"] == "active" for docs in observations.values() for d in docs)
        assert target != ["archived-password"], "Old behavior must not be accepted"
        print("PASS active-only invariant; previous password result rejected", flush=True)
    print(f"PASS password contract: {expected_version}", flush=True)


if __name__ == "__main__":
    main()
