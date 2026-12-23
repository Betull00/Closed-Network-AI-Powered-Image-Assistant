
from PIL import Image

from src.assistant.inference_service import process_request
from src.assistant.schemas import AssistantRequest


def test_valid_request_is_prepared(tmp_path):
    image_file = tmp_path / "test.jpg"

    Image.new("RGB", (10, 10), color="white").save(image_file)

    request = AssistantRequest(
        question="  Masada ne var?  ",
        image_path=str(image_file),
    )

    response = process_request(request)

    assert response.success is True
    assert response.metadata["question"] == "Masada ne var?"
    assert response.metadata["image_path"] == str(image_file)
    assert response.metadata["status"] == "ready_for_analysis"


def test_empty_question_returns_error():
    request = AssistantRequest(
        question="   ",
        image_path="test.jpg",
    )

    response = process_request(request)

    assert response.success is False
    assert response.error_message == "Lütfen bir soru yazın."


def test_empty_image_path_returns_error():
    request = AssistantRequest(
        question="Bu görüntüde ne var?",
        image_path="",
    )

    response = process_request(request)

    assert response.success is False
    assert response.error_message == "Lütfen bir görüntü seçin."


def test_non_string_question_returns_error():
    request = AssistantRequest(
        question=None,
        image_path="test.jpg",
    )

    response = process_request(request)

    assert response.success is False
    assert response.error_message == "Soru metin tipinde olmalıdır."


def test_missing_image_file_returns_error(tmp_path):
    image_path = tmp_path / "olmayan.jpg"

    request = AssistantRequest(
        question="Bu görüntüde ne var?",
        image_path=str(image_path),
    )

    response = process_request(request)

    assert response.success is False
    assert response.error_message == "Görüntü dosyası bulunamadı."


def test_unsupported_extension_returns_error(tmp_path):
    image_file = tmp_path / "test.gif"
    Image.new("RGB", (10, 10), color="white").save(image_file)

    request = AssistantRequest(
        question="Bu görüntüde ne var?",
        image_path=str(image_file),
    )

    response = process_request(request)

    assert response.success is False
    assert response.error_message == "Desteklenmeyen görüntü uzantısı."


def test_oversized_image_returns_error(tmp_path):
    image_file = tmp_path / "test.jpg"
    Image.new("RGB", (10, 10), color="white").save(image_file)

    request = AssistantRequest(
        question="Bu görüntüde ne var?",
        image_path=str(image_file),
    )
    config = {
        "image": {
            "max_size_mb": 0.000001,
            "allowed_extensions": [".jpg"],
        }
    }

    response = process_request(request, config=config)

    assert response.success is False
    assert response.error_message == "Görüntü dosyası izin verilen boyutu aşıyor."


def test_allowed_extensions_come_from_config(tmp_path):
    image_file = tmp_path / "test.jpg"
    Image.new("RGB", (10, 10), color="white").save(image_file)

    request = AssistantRequest(
        question="Bu görüntüde ne var?",
        image_path=str(image_file),
    )
    config = {
        "image": {
            "max_size_mb": 10,
            "allowed_extensions": [".png"],
        }
    }

    response = process_request(request, config=config)

    assert response.success is False
    assert response.error_message == "Desteklenmeyen görüntü uzantısı."
