"""Offline external-judge tests for the 4-node LangGraph AP Auditor Agent."""

import json
from pathlib import Path

from src.agents import auditor_graph as ag
from src.agents.schemas import AuditVerdict, VisionRecoveryResult


def _mock_verdict(action: str = "HOLD_FOR_REVIEW", risk: str = "MEDIUM") -> AuditVerdict:
    return AuditVerdict(
        invoice_id="TEST-1",
        action=action,
        risk_level=risk,
        rationale="Grounded test verdict.",
        evidence_cited=["TEST_FLAG"],
        recommended_next_step="Review in AP queue.",
    )


def test_graph_routes_to_vision_on_missing_vendor(monkeypatch, tmp_path: Path):
    vision_called = {"count": 0}

    monkeypatch.setattr(
        ag,
        "load_audited_invoice",
        lambda inv_id: {
            "invoice_id": inv_id,
            "doc_type": "INVOICE",
            "source_file": "BATCH_OF_MIXED_INVOICES.pdf",
            "pages": "2",
            "vendor_name": None,
            "status": "FLAGGED",
            "flags": ["MISSING_VENDOR_NAME"],
        },
    )

    def fake_vision(source_file, pages):
        vision_called["count"] += 1
        return VisionRecoveryResult(
            recovered_vendor_name="MJ Complete Office Supply",
            confidence=0.95,
            evidence_note="Header logo.",
        )

    monkeypatch.setattr(ag, "recover_vendor_via_vision", fake_vision)
    monkeypatch.setattr(ag, "get_vendor_history", lambda v: [])
    monkeypatch.setattr(ag, "retrieve_document_evidence", lambda inv_id: [{"metadata": {}, "excerpt": "sample"}])
    monkeypatch.setattr(ag, "_call_verdict_llm", lambda payload: _mock_verdict("HOLD_FOR_REVIEW", "MEDIUM"))
    monkeypatch.setattr(ag, "TRACES_DIR", tmp_path)

    result = ag.run_auditor("123598", save_trace=True)

    assert result["vision_invoked"] is True
    assert vision_called["count"] == 1
    assert result["resolved_vendor_name"] == "MJ Complete Office Supply"
    assert [s["node"] for s in result["trace"]] == [
        "load_and_audit",
        "vision_recover_vendor",
        "gather_evidence",
        "synthesize_verdict",
    ]
    trace_file = tmp_path / "trace_123598.json"
    assert trace_file.exists()
    saved = json.loads(trace_file.read_text(encoding="utf-8"))
    assert saved["verdict"]["action"] == "HOLD_FOR_REVIEW"


def test_graph_skips_vision_when_vendor_present(monkeypatch):
    def fail_if_called(*args, **kwargs):
        raise AssertionError("Vision must NOT be invoked when vendor_name is present!")

    monkeypatch.setattr(
        ag,
        "load_audited_invoice",
        lambda inv_id: {
            "invoice_id": inv_id,
            "doc_type": "INVOICE",
            "source_file": "BATCH_OF_MIXED_INVOICES.pdf",
            "pages": "13",
            "vendor_name": "Durial Bureautique",
            "status": "FLAGGED",
            "flags": ["SHORT_VENDOR_GAP(gap_days=0, prev_invoice=772966)"],
        },
    )
    monkeypatch.setattr(ag, "recover_vendor_via_vision", fail_if_called)
    monkeypatch.setattr(ag, "get_vendor_history", lambda v: [{"invoice_id": "772966"}])
    monkeypatch.setattr(ag, "retrieve_document_evidence", lambda inv_id: [{"metadata": {}, "excerpt": "sample"}])
    monkeypatch.setattr(ag, "_call_verdict_llm", lambda payload: _mock_verdict("HOLD_FOR_REVIEW", "MEDIUM"))

    result = ag.run_auditor("764084", save_trace=False)

    assert result["vision_invoked"] is False
    assert [s["node"] for s in result["trace"]] == [
        "load_and_audit",
        "gather_evidence",
        "synthesize_verdict",
    ]


def test_graph_handles_unknown_invoice_gracefully(monkeypatch):
    monkeypatch.setattr(ag, "load_audited_invoice", lambda inv_id: None)

    result = ag.run_auditor("NON_EXISTENT_999", save_trace=False)

    assert result["verdict"] is None
    assert "not found" in (result["error"] or "").lower()
    assert len(result["trace"]) == 1
    assert result["trace"][0]["status"] == "ERROR"