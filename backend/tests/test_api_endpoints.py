import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_analyze_demo_repository_endpoint():
    response = client.post("/api/analyze/demo")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["total_files"] >= 4
    assert data["total_loc"] > 50
    assert data["critical_issues"] >= 1
    
    analysis_id = data["id"]

    # Test findings retrieval
    findings_resp = client.get(f"/api/analysis/{analysis_id}/findings")
    assert findings_resp.status_code == 200
    findings = findings_resp.json()
    assert len(findings) > 0

    # Test failure paths
    fp_resp = client.get(f"/api/analysis/{analysis_id}/failure-paths")
    assert fp_resp.status_code == 200
    assert len(fp_resp.json()) > 0

    # Test architecture recommendations
    arch_resp = client.get(f"/api/analysis/{analysis_id}/architecture")
    assert arch_resp.status_code == 200
    assert len(arch_resp.json()) > 0

    # Test JSON report download
    json_resp = client.get(f"/api/analysis/{analysis_id}/report/json")
    assert json_resp.status_code == 200
    assert "CodeLens" in json_resp.text

    # Test PDF report download
    pdf_resp = client.get(f"/api/analysis/{analysis_id}/report/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
