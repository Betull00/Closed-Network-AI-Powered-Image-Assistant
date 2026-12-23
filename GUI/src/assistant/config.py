from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"


def load_config() -> dict:
    """Proje ayarlarını YAML dosyasından yükler."""
    with CONFIG_PATH.open("r", encoding="utf-8-sig") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Yapılandırma dosyası geçerli bir sözlük içermelidir.")

    return config


def get_image_limits(config: dict) -> tuple[set[str], int]:
    """Görüntü uzantılarını ve maksimum boyutu yapılandırmadan okur."""
    image_config = config.get("image")
    if not isinstance(image_config, dict):
        raise ValueError("Yapılandırmada geçerli bir image bölümü bulunmalıdır.")

    extensions = image_config.get("allowed_extensions")
    if not isinstance(extensions, list) or not extensions:
        raise ValueError("allowed_extensions listesi gerekli.")

    allowed_extensions = {str(extension).lower() for extension in extensions}

    max_size_mb = image_config.get("max_size_mb")
    if not isinstance(max_size_mb, (int, float)) or max_size_mb <= 0:
        raise ValueError("max_size_mb pozitif bir sayı olmalıdır.")

    max_bytes = int(max_size_mb * 1024 * 1024)
    return allowed_extensions, max_bytes
