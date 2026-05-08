from pathlib import Path
from typing import Any
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.core.config import get_settings


class CodeGenerationService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.env = Environment(
            loader=FileSystemLoader("app/templates"),
            autoescape=select_autoescape(enabled_extensions=("html", "xml")),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def generate_angular(self, state: dict[str, Any]) -> Path:
        config = state["config"]
        project_name = config["project_name"] if isinstance(config, dict) else config.project_name
        api_base_url = config.get("api_base_url") if isinstance(config, dict) else config.api_base_url
        target = self.settings.output_dir / "frontend" / f"{project_name}-frontend"
        (target / "src/app/core/interceptors").mkdir(parents=True, exist_ok=True)
        (target / "src/app/features/dashboard").mkdir(parents=True, exist_ok=True)
        (target / "src/environments").mkdir(parents=True, exist_ok=True)
        context = {
            "project_name": project_name,
            "api_base_url": api_base_url,
            "angular_major": self.settings.angular_major,
        }
        self._render("angular/package.json.j2", target / "package.json", context)
        self._render("angular/src/app/app.routes.ts.j2", target / "src/app/app.routes.ts", context)
        self._render("angular/src/app/app.config.ts.j2", target / "src/app/app.config.ts", context)
        self._render("angular/src/app/core/api.service.ts.j2", target / "src/app/core/api.service.ts", context)
        self._render("angular/src/environments/environment.ts.j2", target / "src/environments/environment.ts", context)
        return target

    def generate_dotnet(self, state: dict[str, Any]) -> Path:
        config = state["config"]
        project_name = config["project_name"] if isinstance(config, dict) else config.project_name
        namespace = config["namespace"] if isinstance(config, dict) else config.namespace
        target = self.settings.output_dir / "backend" / f"{project_name}-api"
        for folder in ["Domain", "Application", "Infrastructure", "WebAPI/Controllers", "Tests"]:
            (target / folder).mkdir(parents=True, exist_ok=True)
        context = {"project_name": project_name, "namespace": namespace}
        self._render("dotnet/Solution.sln.j2", target / f"{project_name}.sln", context)
        self._render("dotnet/WebAPI.csproj.j2", target / "WebAPI" / f"{namespace}.WebAPI.csproj", context)
        self._render("dotnet/Program.cs.j2", target / "WebAPI" / "Program.cs", context)
        self._render(
            "dotnet/Controllers/HealthController.cs.j2",
            target / "WebAPI" / "Controllers" / "HealthController.cs",
            context,
        )
        return target

    def _render(self, template: str, destination: Path, context: dict[str, Any]) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self.env.get_template(template).render(**context), encoding="utf-8")
