from pathlib import Path

from PIL import Image, UnidentifiedImageError

from src.assistant.config import get_image_limits, load_config
from src.assistant.ollama_client import analyze_image
from src.assistant.schemas import AssistantRequest, AssistantResponse
from src.assistant.textnorm import normalize_question


def process_request(
    request: AssistantRequest,
    config: dict | None = None,
) -> AssistantResponse:
    """Kullanıcı isteğini kontrol eder ve analiz sürecine hazırlar."""

    try:
        question = normalize_question(request.question)

        if not question:
            return AssistantResponse(
                answer="",
                success=False,
                error_message="Lütfen bir soru yazın.",
            )

        if not request.image_path:
            return AssistantResponse(
                answer="",
                success=False,
                error_message="Lütfen bir görüntü seçin.",
            )

        image_path = Path(request.image_path)

        if not image_path.is_file():
            return AssistantResponse(
                answer="",
                success=False,
                error_message="Görüntü dosyası bulunamadı.",
            )

        if config is None:
            config = load_config()

        allowed_extensions, max_bytes = get_image_limits(config)

        if image_path.suffix.lower() not in allowed_extensions:
            return AssistantResponse(
                answer="",
                success=False,
                error_message="Desteklenmeyen görüntü uzantısı.",
            )

        if image_path.stat().st_size > max_bytes:
            return AssistantResponse(
                answer="",
                success=False,
                error_message="Görüntü dosyası izin verilen boyutu aşıyor.",
            )

        try:
            with Image.open(image_path) as image:
                image.verify()
        except (UnidentifiedImageError, OSError, ValueError):
            return AssistantResponse(
                answer="",
                success=False,
                error_message="Dosya geçerli bir görüntü değil.",
            )

        return AssistantResponse(
            answer="",
            success=True,
            metadata={
                "question": question,
                "image_path": str(image_path),
                "status": "ready_for_analysis",
            },
        )
    except (TypeError, ValueError) as error:
        return AssistantResponse(
            answer="",
            success=False,
            error_message=str(error),
        )


def analyze_request(
    request: AssistantRequest,
    config: dict | None = None,
) -> AssistantResponse:
    """Girdiyi doğrular ve Ollama ile görüntü analizini gerçekleştirir."""
    prepared = process_request(request, config)
    if not prepared.success:
        return prepared

    if config is None:
        config = load_config()

    try:
        answer = analyze_image(
            prepared.metadata["image_path"],
            prepared.metadata["question"],
            config,
        )
        return AssistantResponse(
            answer=answer,
            success=True,
            metadata={**prepared.metadata, "status": "completed"},
        )
    except (RuntimeError, ValueError) as error:
        return AssistantResponse(
            answer="",
            success=False,
            error_message=str(error),
            metadata=prepared.metadata,
        )

