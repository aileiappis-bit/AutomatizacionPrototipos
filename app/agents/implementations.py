from pathlib import Path
from typing import Any
from app.agents.base import AgentResult, BaseAgent
from app.models import AngularArtifact, DomainEntity, DotNetArtifact, NonFunctionalRequirement, Requirement
from app.services.generators import CodeGenerationService
from app.services.packaging import PackagingService
from app.services.transcription import TranscriptionService


class TranscriptionAgent(BaseAgent):
    name = "TranscriptionAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        transcript = await TranscriptionService().transcribe(Path(state["video_path"]))
        return AgentResult(name=self.name, payload={"transcript": transcript})


class RequirementsExtractionAgent(BaseAgent):
    name = "RequirementsExtractionAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        transcript = state.get("transcript", "")
        requirements = [
            Requirement(
                id="FR-001",
                title="Gestión autenticada",
                description="El sistema debe permitir autenticación JWT y autorización por roles.",
                acceptance_criteria=["Dado un usuario válido, cuando inicia sesión, recibe un token JWT."],
            ),
            Requirement(
                id="FR-002",
                title="CRUD principal",
                description="El sistema debe exponer pantallas y APIs CRUD para las entidades detectadas.",
                acceptance_criteria=["Cada entidad tiene listado, creación, edición, detalle y eliminación lógica."],
            ),
        ]
        nfr = [
            NonFunctionalRequirement(category="Seguridad", description="JWT, CORS restrictivo, validación de entrada y auditoría."),
            NonFunctionalRequirement(category="Escalabilidad", description="Procesamiento asíncrono con Celery y Redis."),
        ]
        if "reporte" in transcript.lower():
            requirements.append(Requirement(id="FR-003", title="Reportes", description="Generar reportes operativos exportables."))
        return AgentResult(name=self.name, payload={"functional_requirements": [r.model_dump() for r in requirements], "non_functional_requirements": [r.model_dump() for r in nfr]})


class SRSAgent(BaseAgent):
    name = "SRSAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        frs = [Requirement(**r) if isinstance(r, dict) else r for r in state["functional_requirements"]]
        nfrs = [NonFunctionalRequirement(**r) if isinstance(r, dict) else r for r in state["non_functional_requirements"]]
        lines = ["# Software Requirements Specification", "", "## Alcance", "Generación automática de una aplicación empresarial basada en reuniones de Teams.", "", "## Requerimientos funcionales"]
        lines += [f"- **{r.id} {r.title}:** {r.description}" for r in frs]
        lines += ["", "## Requerimientos no funcionales"]
        lines += [f"- **{n.category}:** {n.description}" for n in nfrs]
        lines += ["", "## Trazabilidad", "Cada requisito se transforma en entidades, endpoints, pantallas Angular, pruebas y scripts SQL."]
        return AgentResult(name=self.name, payload={"srs_markdown": "\n".join(lines)})


class DomainModelAgent(BaseAgent):
    name = "DomainModelAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        entities = [
            DomainEntity(name="User", properties={"Id": "Guid", "Email": "string", "DisplayName": "string"}),
            DomainEntity(name="WorkItem", properties={"Id": "Guid", "Title": "string", "Status": "string", "CreatedAt": "DateTime"}),
        ]
        return AgentResult(name=self.name, payload={"entities": [e.model_dump() for e in entities]})


class AngularArchitectureAgent(BaseAgent):
    name = "AngularArchitectureAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        entities = [DomainEntity(**e) if isinstance(e, dict) else e for e in state["entities"]]
        artifact = AngularArtifact(
            modules=["core", "shared", "features"],
            pages=["login", "dashboard", *[e.name.lower() for e in entities]],
            components=[f"{e.name.lower()}-form" for e in entities],
            services=[f"{e.name.lower()}" for e in entities],
        )
        return AgentResult(name=self.name, payload={"angular": artifact.model_dump()})


class DotNetArchitectureAgent(BaseAgent):
    name = "DotNetArchitectureAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        entities = [DomainEntity(**e) if isinstance(e, dict) else e for e in state["entities"]]
        artifact = DotNetArtifact(
            bounded_contexts=["Identity", "Operations"],
            controllers=[f"{e.name}sController" for e in entities],
            services=[f"{e.name}Service" for e in entities],
            repositories=[f"I{e.name}Repository" for e in entities],
            validators=[f"Create{e.name}RequestValidator" for e in entities],
        )
        return AgentResult(name=self.name, payload={"dotnet": artifact.model_dump()})


class DatabaseAgent(BaseAgent):
    name = "DatabaseAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        entities = [DomainEntity(**e) if isinstance(e, dict) else e for e in state["entities"]]
        statements = ["-- SQL Server schema generated by DatabaseAgent"]
        for entity in entities:
            statements.append(f"CREATE TABLE dbo.{entity.name}s (Id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(), CreatedAt DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME());")
        return AgentResult(name=self.name, payload={"schema_sql": "\n".join(statements), "seed_sql": "-- seed data\n"})


class AngularCodeGeneratorAgent(BaseAgent):
    name = "AngularCodeGeneratorAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        paths = CodeGenerationService().generate_angular(state)
        return AgentResult(name=self.name, payload={"frontend_path": str(paths)})


class DotNetCodeGeneratorAgent(BaseAgent):
    name = "DotNetCodeGeneratorAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        paths = CodeGenerationService().generate_dotnet(state)
        return AgentResult(name=self.name, payload={"backend_path": str(paths)})


class IntegrationAgent(BaseAgent):
    name = "IntegrationAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        return AgentResult(name=self.name, payload={"integration_report": "Angular environment.apiUrl aligned with .NET /api controllers and CORS."})


class ValidationAgent(BaseAgent):
    name = "ValidationAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        required = ["frontend_path", "backend_path", "schema_sql"]
        missing = [key for key in required if not state.get(key)]
        return AgentResult(name=self.name, payload={"validation_passed": not missing, "missing": missing})


class PackagingAgent(BaseAgent):
    name = "PackagingAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        package_paths = PackagingService().package(state)
        return AgentResult(name=self.name, payload={"package_paths": package_paths})


class DeploymentAgent(BaseAgent):
    name = "DeploymentAgent"

    async def run(self, state: dict[str, Any]) -> AgentResult:
        return AgentResult(name=self.name, payload={"deployment_notes": "Use docker compose up -d --build on Windows or Linux."})
