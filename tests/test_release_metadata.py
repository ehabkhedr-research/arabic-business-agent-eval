"""Release and Zenodo metadata consistency tests."""

import json
from pathlib import Path
import re
import yaml

from ar_biz_agent_eval import __version__

ROOT = Path(__file__).resolve().parent.parent

VALID_ZENODO_SCHEMES = {
    "ark",
    "arxiv",
    "ads",
    "doi",
    "ean13",
    "handle",
    "isbn",
    "issn",
    "istc",
    "lsid",
    "pmid",
    "purl",
    "upc",
    "url",
    "urn",
    "swh",
}

VALID_ZENODO_RELATIONS = {
    "cites",
    "isCitedBy",
    "isSupplementTo",
    "isSupplementedBy",
    "isDocumentedBy",
    "documents",
    "isDescribedBy",
    "describes",
    "isPartOf",
    "hasPart",
    "isPreviousVersionOf",
    "isNewVersionOf",
}


def test_version_consistency_across_manifests():
    """Verify package __version__, pyproject.toml, CITATION.cff, and CHANGELOG.md match."""
    pyproject_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', pyproject_text, re.MULTILINE)
    assert m is not None, "Could not find version in pyproject.toml"
    assert m.group(1) == __version__

    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert citation["version"] == __version__

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{__version__}]" in changelog


def test_zenodo_json_schema_compliance():
    """Verify .zenodo.json parses cleanly and obeys Zenodo GitHub deposit rules."""
    data = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))

    assert data["title"]
    assert data["upload_type"] == "software"
    assert data["license"] == "Apache-2.0"
    assert "version" not in data, ".zenodo.json must let Zenodo inherit the GitHub release tag"

    creators = data.get("creators", [])
    assert creators, ".zenodo.json must define at least one creator"
    assert any(c.get("orcid") == "0009-0004-9996-5407" for c in creators)

    for rel in data.get("related_identifiers", []):
        assert rel["scheme"] in VALID_ZENODO_SCHEMES
        assert rel["relation"] in VALID_ZENODO_RELATIONS
        assert rel["identifier"].startswith("https://")
