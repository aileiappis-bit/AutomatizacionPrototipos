from pathlib import Path
from shutil import make_archive
from typing import Any
from app.core.config import get_settings


class PackagingService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def package(self, state: dict[str, Any]) -> dict[str, str]:
        config = state["config"]
        project_name = config["project_name"] if isinstance(config, dict) else config.project_name
        delivery = self.settings.output_dir / "delivery"
        database = self.settings.output_dir / "database"
        requirements = self.settings.output_dir / "requirements"
        delivery.mkdir(parents=True, exist_ok=True)
        database.mkdir(parents=True, exist_ok=True)
        requirements.mkdir(parents=True, exist_ok=True)
        (database / "schema.sql").write_text(state.get("schema_sql", ""), encoding="utf-8")
        (database / "seed.sql").write_text(state.get("seed_sql", ""), encoding="utf-8")
        (requirements / "srs.md").write_text(state.get("srs_markdown", ""), encoding="utf-8")
        frontend_zip = make_archive(
            str(self.settings.output_dir / "frontend" / f"{project_name}-frontend"),
            "zip",
            state["frontend_path"],
        )
        backend_zip = make_archive(
            str(self.settings.output_dir / "backend" / f"{project_name}-api"),
            "zip",
            state["backend_path"],
        )
        complete_zip = make_archive(
            str(delivery / f"{project_name}-complete"), "zip", self.settings.output_dir
        )
        return {"frontend_zip": frontend_zip, "backend_zip": backend_zip, "complete_zip": complete_zip}
