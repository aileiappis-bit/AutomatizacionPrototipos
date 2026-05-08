from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.models import Project
from app.db.session import get_db
from app.models import GenerateProjectRequest, ProjectRead, ProjectStatus
from app.workflows.generation import run_generation_pipeline, run_requirements_pipeline

router = APIRouter()


@router.post("/videos/upload", response_model=ProjectRead, status_code=201)
async def upload_video(file: UploadFile = File(...), db: Session = Depends(get_db)) -> Project:
    settings = get_settings()
    safe_name = Path(file.filename or "teams-meeting.mp4").name
    destination = settings.upload_dir / safe_name
    destination.write_bytes(await file.read())
    project = Project(status=ProjectStatus.uploaded, video_path=str(destination))
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.post("/transcriptions/process", response_model=ProjectRead)
async def process_transcription(
    project_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)
) -> Project:
    project = db.get(Project, project_id)
    if not project or not project.video_path:
        raise HTTPException(status_code=404, detail="Project/video not found")
    project.status = ProjectStatus.transcribing
    db.commit()
    background_tasks.add_task(_transcribe_and_extract, project.id)
    db.refresh(project)
    return project


@router.post("/requirements/extract", response_model=ProjectRead)
async def extract_requirements(
    project_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)
) -> Project:
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    background_tasks.add_task(_transcribe_and_extract, project.id)
    return project


@router.post("/projects/generate", response_model=ProjectRead)
async def generate_project(
    request: GenerateProjectRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> Project:
    project = db.get(Project, request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    project.name = request.config.project_name
    project.namespace = request.config.namespace
    project.status = ProjectStatus.generating
    db.commit()
    background_tasks.add_task(_generate_project, project.id, request.model_dump(mode="json"))
    db.refresh(project)
    return project


@router.get("/projects/{project_id}", response_model=ProjectRead)
def get_project(project_id: int, db: Session = Depends(get_db)) -> Project:
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/projects/{project_id}/download")
def download_project(project_id: int, db: Session = Depends(get_db)) -> FileResponse:
    project = db.get(Project, project_id)
    complete_zip = (project.generated_paths or {}).get("complete_zip") if project else None
    if not complete_zip or not Path(complete_zip).exists():
        raise HTTPException(status_code=404, detail="ZIP not available")
    return FileResponse(complete_zip, filename=Path(complete_zip).name, media_type="application/zip")


async def _transcribe_and_extract(project_id: int) -> None:
    from app.db.session import SessionLocal
    db = SessionLocal()
    try:
        project = db.get(Project, project_id)
        if not project:
            return
        state = {
            "video_path": project.video_path,
            "config": {
                "project_name": "DraftProject",
                "namespace": "Draft.Project",
                "api_base_url": "https://localhost:5001/api",
            },
        }
        result = await run_requirements_pipeline(state)
        project.transcript = result["transcript"]
        project.requirements = {
            "functional": result["functional_requirements"],
            "non_functional": result["non_functional_requirements"],
        }
        project.srs_markdown = result["srs_markdown"]
        project.status = ProjectStatus.requirements_ready
        db.commit()
    except Exception as exc:  # persisted job boundary
        project = db.get(Project, project_id)
        if project:
            project.status = ProjectStatus.failed
            project.error_message = str(exc)
            db.commit()
    finally:
        db.close()


async def _generate_project(project_id: int, request: dict) -> None:
    from app.db.session import SessionLocal
    db = SessionLocal()
    try:
        project = db.get(Project, project_id)
        if not project:
            return
        state = {
            "video_path": project.video_path,
            "transcript": project.transcript or "",
            "config": request["config"],
        }
        result = await run_generation_pipeline(state)
        project.generated_paths = result["package_paths"]
        project.srs_markdown = request.get("edited_srs_markdown") or result["srs_markdown"]
        project.status = ProjectStatus.completed
        db.commit()
    except Exception as exc:  # persisted job boundary
        project = db.get(Project, project_id)
        if project:
            project.status = ProjectStatus.failed
            project.error_message = str(exc)
            db.commit()
    finally:
        db.close()
