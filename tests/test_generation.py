import asyncio
from pathlib import Path
from app.workflows.generation import run_generation_pipeline


def test_pipeline_generates_delivery(tmp_path, monkeypatch):
    video = tmp_path / "meeting.mp4"
    video.write_bytes(b"fake")
    monkeypatch.setenv("GENERATOR_OUTPUT_DIR", str(tmp_path / "output"))
    state = {
        "video_path": str(video),
        "config": {"project_name": "AcmePortal", "namespace": "Acme.Portal", "api_base_url": "https://localhost:5001/api"},
    }
    result = asyncio.run(run_generation_pipeline(state))
    assert result["validation_passed"] is True
    assert Path(result["package_paths"]["complete_zip"]).exists()
