from datetime import datetime
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field


class ProjectStatus(StrEnum):
    uploaded = "uploaded"
    transcribing = "transcribing"
    requirements_ready = "requirements_ready"
    configured = "configured"
    generating = "generating"
    completed = "completed"
    failed = "failed"


class ArchitectureType(StrEnum):
    clean = "clean"
    clean_cqrs = "clean_cqrs"


class Requirement(BaseModel):
    id: str
    title: str
    description: str
    priority: str = "must"
    acceptance_criteria: list[str] = Field(default_factory=list)


class NonFunctionalRequirement(BaseModel):
    category: str
    description: str
    target_metric: str | None = None


class DomainEntity(BaseModel):
    name: str
    properties: dict[str, str]
    relationships: list[str] = Field(default_factory=list)


class AngularArtifact(BaseModel):
    modules: list[str] = Field(default_factory=list)
    pages: list[str] = Field(default_factory=list)
    components: list[str] = Field(default_factory=list)
    services: list[str] = Field(default_factory=list)
    guards: list[str] = Field(default_factory=lambda: ["auth"])
    interceptors: list[str] = Field(default_factory=lambda: ["auth-token", "error"])


class DotNetArtifact(BaseModel):
    bounded_contexts: list[str] = Field(default_factory=list)
    controllers: list[str] = Field(default_factory=list)
    services: list[str] = Field(default_factory=list)
    repositories: list[str] = Field(default_factory=list)
    validators: list[str] = Field(default_factory=list)


class ProjectConfig(BaseModel):
    project_name: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_-]{2,63}$")
    namespace: str = Field(pattern=r"^[A-Za-z][A-Za-z0-9_.]+$")
    architecture: ArchitectureType = ArchitectureType.clean
    api_base_url: str = "https://localhost:5001/api"
    use_cqrs: bool = False


class ProjectSpec(BaseModel):
    project_id: int | None = None
    config: ProjectConfig
    transcript: str
    functional_requirements: list[Requirement]
    non_functional_requirements: list[NonFunctionalRequirement]
    entities: list[DomainEntity]
    angular: AngularArtifact
    dotnet: DotNetArtifact
    srs_markdown: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ProjectRead(BaseModel):
    id: int
    name: str | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    download_path: str | None = None


class GenerateProjectRequest(BaseModel):
    project_id: int
    config: ProjectConfig
    approved_requirements: list[Requirement] | None = None
    edited_srs_markdown: str | None = None
