"""Small stdlib client for Ollama's local vision generation API."""

import base64
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def analyze_image(image_path: str, question: str, config: dict) -> str:
    vlm = config.get("vlm")
    if not isinstance(vlm, dict):
        raise ValueError("Yapılandırmada vlm bölümü bulunamadı.")

    if vlm.get("provider", "ollama") != "ollama":
        raise ValueError("Yalnızca Ollama sağlayıcısı destekleniyor.")

    model = str(vlm.get("model", "")).strip()
    if not model:
        raise ValueError(
            "Model adı yapılandırılmamış. config/config.yaml dosyasındaki "
            "vlm.model değerini kurulu bir Ollama görüntü modeliyle doldurun."
        )

    base_url = str(vlm.get("base_url", "http://127.0.0.1:11434")).rstrip("/")
    timeout = float(vlm.get("timeout_seconds", 120))
    payload = {
        "model": model,
        "prompt": question,
        "images": [base64.b64encode(Path(image_path).read_bytes()).decode("ascii")],
        "stream": False,
    }
    request = Request(
        f"{base_url}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        if error.code == 404:
            raise RuntimeError(
                f"Ollama modeli '{model}' bulunamadı. Önce `ollama pull {model}` çalıştırın."
            ) from error
        raise RuntimeError(f"Ollama isteği başarısız (HTTP {error.code}): {detail}") from error
    except (URLError, TimeoutError, OSError) as error:
        raise RuntimeError(
            "Ollama sunucusuna bağlanılamadı. Ollama'nın çalıştığını ve "
            f"adresin doğru olduğunu kontrol edin: {base_url}"
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RuntimeError("Ollama sunucusundan geçersiz yanıt alındı.") from error

    answer = result.get("response") if isinstance(result, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("Model boş bir yanıt döndürdü.")
    return answer.strip()
