from src.assistant.config import get_image_limits, load_config


def test_config_loads_successfully():
    config = load_config()
    assert isinstance(config, dict)


def test_config_has_required_sections():
    config = load_config()
    assert "app" in config
    assert "image" in config
    assert "vlm" in config
    assert "privacy" in config


def test_vlm_uses_local_server_address():
    config = load_config()
    assert config["vlm"]["base_url"] == "http://127.0.0.1:11434"


def test_image_limits_match_config_file():
    config = load_config()
    allowed_extensions, max_bytes = get_image_limits(config)

    assert allowed_extensions == {".jpg", ".jpeg", ".png", ".webp"}
    assert max_bytes == 10 * 1024 * 1024
