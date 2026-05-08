# Arquitectura empresarial

## Resumen ejecutivo
La plataforma convierte grabaciones de Microsoft Teams en proyectos empresariales completos. El núcleo Python expone una API FastAPI, ejecuta trabajos asíncronos, persiste estado en PostgreSQL, usa Redis/Celery para colas y coordina agentes especializados con una canalización compatible con LangGraph.

## Alto nivel
- **Capa de entrada:** API REST para carga de videos, transcripción, revisión de requisitos, generación y descarga.
- **Orquestación:** workflow multi-agente determinista en desarrollo y adaptable a LangGraph para producción.
- **Persistencia:** PostgreSQL para proyectos, transcripciones, SRS y trazabilidad.
- **Generación:** Jinja2 produce Angular standalone, .NET 8 Web API Clean Architecture y scripts SQL Server.
- **Entrega:** ZIPs individuales y paquete completo en `/output`.

## Diseño multi-agente
1. TranscriptionAgent: extrae/transcribe audio.
2. RequirementsExtractionAgent: clasifica FR/NFR.
3. SRSAgent: crea SRS Markdown, DOCX y PDF en fases posteriores.
4. DomainModelAgent: descubre entidades y reglas de dominio.
5. AngularArchitectureAgent: define rutas, páginas, componentes, guards e interceptors.
6. AngularCodeGeneratorAgent: renderiza proyecto Angular.
7. DotNetArchitectureAgent: define solución Clean Architecture.
8. DotNetCodeGeneratorAgent: renderiza .NET 8 Web API.
9. DatabaseAgent: genera schema.sql y seed.sql SQL Server.
10. IntegrationAgent: valida contratos HTTP, CORS, JWT y environment.ts.
11. ValidationAgent: verifica consistencia de dependencias y artefactos.
12. PackagingAgent: genera ZIPs.
13. DeploymentAgent: produce notas y manifiestos de despliegue.

## Modelo de datos
La tabla `projects` almacena nombre, namespace, estado, ruta de video, transcripción, requisitos JSON, SRS, rutas generadas, errores y marcas temporales.

## Seguridad y producción
- JWT para usuarios del orquestador y JWT generado para backends destino.
- CORS restrictivo por ambiente.
- Auditoría por `agent_trace`, logs estructurados y persistencia de errores.
- Secretos por variables de entorno.
- Validación Pydantic en cada contrato público.

## Roadmap por fases
1. MVP ejecutable: API, carga, agentes base, Jinja2, ZIP y Docker.
2. IA real: Whisper API/local, LLM estructurado, revisión humana y versionado de SRS.
3. Generación avanzada: CRUD por entidad, Angular Material completo, EF Core migrations, tests.
4. Producción: autenticación del orquestador, observabilidad, reintentos Celery, antivirus para uploads.
5. Enterprise: multi-tenant, plantillas por organización, marketplace de patrones y despliegue Kubernetes.
