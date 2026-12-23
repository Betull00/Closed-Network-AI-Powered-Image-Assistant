from PIL import Image

import src.assistant.inference_service as inference_service
from app import MODULES, attach_assistant_file, check_video, handle_image_request, submit_analysis


def test_missing_image_shows_backend_error():
    message = handle_image_request(None, "Görüntüde ne var?", "Fotoğraf analizi")

    assert "**Analiz tamamlanamadı**" in message
    assert "Lütfen bir görüntü seçin." in message
    assert "başarılı bir görüntü analizi" not in message


def test_empty_question_shows_backend_error(tmp_path):
    image_file = tmp_path / "test.jpg"
    Image.new("RGB", (10, 10), color="white").save(image_file)

    message = handle_image_request(str(image_file), "   ", "Fotoğraf analizi")

    assert "**Analiz tamamlanamadı**" in message
    assert "Lütfen bir soru yazın." in message
    assert "başarılı bir görüntü analizi" not in message


def test_valid_input_is_not_presented_as_a_generated_analysis(tmp_path, monkeypatch):
    image_file = tmp_path / "test.jpg"
    Image.new("RGB", (10, 10), color="white").save(image_file)

    def fail_if_model_is_called(*args, **kwargs):
        raise AssertionError("Model entegrasyonu bu aşamada çağrılmamalı.")

    monkeypatch.setattr(inference_service, "analyze_image", fail_if_model_is_called)

    message = handle_image_request(str(image_file), "  Masada ne var?  ", "Fotoğraf analizi")

    assert "bir analiz yanıtı alınamadı" in message
    assert "Ollama" not in message


def test_valid_input_never_displays_a_fabricated_analysis(tmp_path, monkeypatch):
    image_file = tmp_path / "test.jpg"
    Image.new("RGB", (10, 10), color="white").save(image_file)

    def fake_model_response(*args, **kwargs):
        return "Masada bir kitap var."

    monkeypatch.setattr(inference_service, "analyze_image", fake_model_response)

    message = handle_image_request(str(image_file), "  Masada ne var?  ", "Fotoğraf analizi")

    assert "bir analiz yanıtı alınamadı" in message
    assert "Masada bir kitap var." not in message


def test_assistant_profiles_are_specific_to_each_module():
    from app import ASSISTANT_PROFILES, MODULES, demo, show_module

    prompt_sets = []
    for module in MODULES:
        profile = ASSISTANT_PROFILES[module]
        outputs = show_module(module, {})
        prompts = [outputs[index]["value"] for index in range(5, 9)]
        assert profile["title"] in outputs[4]
        assert outputs[9]["value"][0]["content"] == profile["greeting"]
        assert outputs[10]["placeholder"] == profile["placeholder"]
        assert outputs[11]["file_types"] == (["video"] if module == "Video Analizi" else ["image"])
        assert prompts == profile["prompts"]
        prompt_sets.append(tuple(prompts))

    assert len(set(prompt_sets)) == len(MODULES)

    config = demo.get_config_file()
    config_text = str(config)
    assert len(MODULES) == 4
    assert "Metin Tanıma (OCR)" not in config_text
    assert "Analiz Geçmişi" not in config_text
    assert "Raporlar" not in config_text
    assert "Analiz Sonucu" not in config_text
    assert "Sistem hazır" not in config_text
    assert "Yerel çalışma" not in config_text
    image_placeholders = {
        component["props"].get("elem_id"): component["props"].get("placeholder")
        for component in config["components"]
        if component.get("props", {}).get("elem_id") in {
            "nx-upload",
            "nx-object-upload",
            "nx-camera-upload",
        }
    }
    assert len(image_placeholders) == 3
    assert len(set(image_placeholders.values())) == 3


def test_image_metadata_uses_cached_filepath_and_clears(tmp_path):
    from app import render_image_metadata

    image_file = tmp_path / "ornek.png"
    Image.new("RGB", (32, 20), color="white").save(image_file)

    metadata = render_image_metadata(str(image_file))
    assert "ornek.png" in metadata
    assert "32 × 20" in metadata
    assert "PNG" in metadata
    assert "KB" in metadata

    cleared = render_image_metadata(None)
    assert cleared == ""


def test_assistant_attachment_upload_targets_selected_module():
    target_indexes = {
        "Görüntü Analizi": 0,
        "Nesne Tespiti": 1,
        "Video Analizi": 2,
        "Canlı Kamera": 3,
    }

    for module in MODULES:
        updates = attach_assistant_file(module, "sample.png")
        assert updates[target_indexes[module]]["value"] == "sample.png"


def test_gradio_camera_and_upload_labels_are_turkish():
    from app import GRADIO_I18N, _STARTUP_JS

    assert GRADIO_I18N.translations_dict["en"]["image"]["remove_image"] == "Görseli kaldır"
    assert GRADIO_I18N.translations_dict["en"]["video"]["drop_to_upload"].startswith("Video dosyasını")
    assert "Click to Access Webcam" in _STARTUP_JS
    assert "Kamerayı açmak için tıklayın" in _STARTUP_JS


def test_unavailable_video_processing_is_not_presented_as_analysis():
    message = check_video("sample.mp4", "Videodaki olayları özetle")

    assert "bir analiz yanıtı alınamadı" in message
    assert "Video girdisi alındı" not in message
    assert "**Kullanıcı talebi:**" not in message


def test_analysis_reply_is_added_to_chat_history(tmp_path):
    image_file = tmp_path / "chat-image.png"
    Image.new("RGB", (12, 8), color="white").save(image_file)
    histories = {"Görüntü Analizi": [{"role": "assistant", "content": "Karşılama"}]}
    history, cleared_question, updated_histories = submit_analysis(
        "Görüntü Analizi", "Sorumu yanıtla", str(image_file), None, None, None, histories
    )

    assert history[0]["content"] == "Karşılama"
    assert history[-2] == {"role": "user", "content": "Sorumu yanıtla"}
    assert history[-1]["role"] == "assistant"
    assert "bir analiz yanıtı alınamadı" in history[-1]["content"]
    assert cleared_question == ""
    assert updated_histories["Görüntü Analizi"] == history


def test_app_config_has_no_separate_result_or_status_components():
    from app import demo

    config_text = str(demo.get_config_file())
    for removed_id in ("nx-results", "nx-result", "nx-statusbar", "nx-ocr-upload"):
        assert removed_id not in config_text
