from dataclasses import dataclass, field
from typing import Any


@dataclass
class AssistantRequest:
    """Kullanıcının görüntü ve soruyla oluşturduğu istek."""
    question: str
    image_path: str


@dataclass
class AssistantResponse:
    """Görüntü asistanının standart cevap yapısı."""
    answer: str
    success: bool = True
    error_message: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
