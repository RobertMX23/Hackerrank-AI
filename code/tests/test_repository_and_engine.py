from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))

from evidence.engine import EvidenceEngine
from evidence.repository import Repository
from evidence.models import EvidenceStatus


def test_real_request_scope_delivery_and_ad_retrieval():
    repo = Repository(ROOT)
    request = next(iter(repo.requests.values()))
    scopes = repo.scopes_by_case(request["case_id"])
    assert scopes
    deliveries = repo.deliveries_by_scope(scopes[0]["scope_id"])
    if deliveries:
        assert repo.ads_by_ids([deliveries[0]["ad_id"]])
        assert repo.records_by_delivery("outcomes", deliveries[0]["delivery_id"]) is not None


def test_unknown_case():
    try:
        EvidenceEngine(ROOT).build_case_evidence("case_not_real")
    except KeyError:
        pass
    else:
        raise AssertionError("unknown case should raise KeyError")


def test_real_case_package_cutoff_and_serialization():
    package = EvidenceEngine(ROOT).build_case_evidence("case_36")
    assert package.request["case_id"] == "case_36"
    assert all(d.raw["delivery_date"] <= package.request["as_of"] for d in package.deliveries)
    assert all(r.status in EvidenceStatus for r in package.outcomes + package.secondary_reports)
    assert package.to_dict()["request"]["case_id"] == "case_36"
    assert package.evidence_references


def test_missing_reports_remain_empty_and_not_zero():
    package = EvidenceEngine(ROOT).build_case_evidence("case_36")
    # Absence stays represented by an empty report collection; no synthetic zero records are made.
    assert all("synthetic_zero" not in r.raw for r in package.outcomes)
