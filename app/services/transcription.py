from pathlib import Path


class TranscriptionService:
    """Adapter for OpenAI Whisper API or local Whisper.

    The production implementation should stream extracted audio chunks to the selected provider. The
    baseline returns deterministic text when no provider credentials are configured, enabling offline
    development and tests.
    """

    async def transcribe(self, media_path: Path) -> str:
        if not media_path.exists():
            raise FileNotFoundError(media_path)
        return (
            "Transcripción simulada de reunión Microsoft Teams. "
            "Se requiere login, dashboard, CRUD de elementos de trabajo, reportes, auditoría y API segura."
        )
