# Teams-to-Enterprise Generator

Plataforma instalable en Windows o Linux para generar aplicaciones Angular y .NET 8 Web API desde grabaciones de Microsoft Teams mediante una arquitectura multi-agente.

> Nota de versión: el scaffold usa Angular major `21` como línea estable verificada para mayo de 2026; Angular 22 aparece en prerelease/next al momento de diseño. El valor se puede cambiar con `GENERATOR_ANGULAR_MAJOR`.

## Entregables

```text
/output/
  /requirements/srs.md
  /frontend/<ProjectName>-frontend.zip
  /backend/<ProjectName>-api.zip
  /database/schema.sql
  /database/seed.sql
  /delivery/<ProjectName>-complete.zip
```

## API principal

- `POST /videos/upload`
- `POST /transcriptions/process`
- `POST /requirements/extract`
- `POST /projects/generate`
- `GET /projects/{id}`
- `GET /projects/{id}/download`

## Instalación local

### Linux

```bash
scripts/install-linux.sh
uvicorn app.main:app --reload
```

### Windows PowerShell

```powershell
.\scripts\install-windows.ps1
uvicorn app.main:app --reload
```

### Docker

```bash
docker compose up -d --build
```

## Flujo funcional

1. El usuario sube video de Teams.
2. El sistema extrae/transcribe audio con Whisper API o Whisper local.
3. Agentes extraen requerimientos y generan SRS.
4. El usuario revisa requisitos y configura proyecto: nombre, namespace y arquitectura.
5. Se generan Angular, .NET 8 Web API, scripts SQL Server e integración.
6. El sistema valida y empaqueta artefactos descargables.

## Estructura

```text
app/api        Endpoints FastAPI
app/agents     Agentes y prompts especializados
app/db         SQLAlchemy y esquema base
app/services   Transcripción, generación y empaquetado
app/templates  Plantillas Jinja2 Angular y .NET
app/workflows  Pipeline compatible con LangGraph
docs           Documentación técnica
scripts        Instalación Windows/Linux
```
