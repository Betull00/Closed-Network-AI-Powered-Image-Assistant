import html
from functools import partial
from pathlib import Path

import gradio as gr
from PIL import Image

from src.assistant.inference_service import process_request
from src.assistant.schemas import AssistantRequest


APP_NAME = "NEXORAI"

MODULE_PHOTO = "Görüntü Analizi"
MODULE_OBJECT = "Nesne Tespiti"
MODULE_VIDEO = "Video Analizi"
MODULE_CAMERA = "Canlı Kamera"

MODULES = [
    MODULE_PHOTO,
    MODULE_OBJECT,
    MODULE_VIDEO,
    MODULE_CAMERA,
]

ASSISTANT_PROFILES = {
    MODULE_PHOTO: {
        "title": "Görüntü Analizi Asistanı",
        "greeting": "Merhaba! Görüntünüzü seçin ve içeriği hakkında sorunuzu yazın.",
        "placeholder": "Görüntü analizi için örnek sorunuzu yazın...",
        "prompts": [
            "Bu görüntüyü ayrıntılı olarak açıkla.",
            "Görüntüdeki nesneleri listele.",
            "Görüntünün ortamını ve bağlamını yorumla.",
            "Görüntüde dikkat çeken ayrıntıları bul.",
        ],
    },
    MODULE_OBJECT: {
        "title": "Nesne Tespiti Asistanı",
        "greeting": "Merhaba! Görüntünüzdeki nesneler hakkında neyi incelemek istersiniz?",
        "placeholder": "Nesne tespiti için örnek sorunuzu yazın...",
        "prompts": [
            "Görüntüdeki tüm nesneleri tespit et.",
            "Nesnelerin konumlarını göster.",
            "Nesneleri sınıflarına göre listele.",
            "Görüntüdeki nesnelerin sayısını belirle.",
        ],
    },
    MODULE_VIDEO: {
        "title": "Video Analizi Asistanı",
        "greeting": "Merhaba! Video dosyanızı seçin ve incelemek istediğiniz konuyu yazın.",
        "placeholder": "Video modülü için örnek sorunuzu yazın...",
        "prompts": [
            "Videoda neler olduğunu özetle.",
            "Videodaki önemli olayları belirle.",
            "Videoda görülen nesneleri listele.",
            "Video içerisindeki sahne değişimlerini incele.",
        ],
    },
    MODULE_CAMERA: {
        "title": "Kamera Asistanı",
        "greeting": "Merhaba! Kameradan bir kare alın ve görüntü hakkında sorunuzu yazın.",
        "placeholder": "Kamera modülü için örnek sorunuzu yazın...",
        "prompts": [
            "Kameranın gördüğü ortamı açıkla.",
            "Görüntüdeki nesneleri tespit et.",
            "Ortamdaki değişiklikleri incele.",
            "Kameradaki dikkat çekici durumları bildir.",
        ],
    },
}

APP_THEME = gr.themes.Base(
    primary_hue="red",
    secondary_hue="stone",
    neutral_hue="slate",
)

GRADIO_TRANSLATIONS = {
    "common": {
        "clear": "Temizle",
        "close": "Kapat",
        "download": "İndir",
        "fullscreen": "Tam ekran",
        "share": "Paylaş",
        "upload": "Yükle",
    },
    "image": {
        "allow_webcam_access": "Kamera erişimine izin verin.",
        "drop_to_upload": "Görseli yüklemek için buraya bırakın.",
        "remove_image": "Görseli kaldır",
    },
    "upload_text": {
        "click_to_upload": "Yüklemek için tıklayın",
        "drop_file": "Dosyayı buraya bırakın",
        "drop_image": "Görseli buraya bırakın",
        "drop_video": "Videoyu buraya bırakın",
        "paste_clipboard": "Panodan yapıştır",
    },
    "video": {
        "drop_to_upload": "Video dosyasını yüklemek için buraya bırakın.",
    },
}
GRADIO_I18N = gr.I18n(en=GRADIO_TRANSLATIONS, tr=GRADIO_TRANSLATIONS)


def handle_image_request(image, question, title: str) -> str:
    """Girdiyi doğrular; model entegrasyonu tamamlanmadığı için analiz başlatmaz."""
    image_path = "" if image is None else str(image)
    request_question = "" if question is None else question

    response = process_request(
        AssistantRequest(
            question=request_question,
            image_path=image_path,
        )
    )

    if not response.success:
        return f"### {title}\n\n**Analiz tamamlanamadı**\n\n{response.error_message}"

    return f"### {title}\n\nBu istek için bir analiz yanıtı alınamadı."
def check_video(video, question):
    if video is None:
        return "### Video seçilmedi\n\nLütfen analiz için bir video dosyası seçin."

    if not question or not question.strip():
        return "### Analiz talebi eksik\n\nLütfen videoyla ilgili sorunuzu yazın."

    return "Bu video isteği için bir analiz yanıtı alınamadı."


def render_image_metadata(image_path: str | None) -> str:
    """Render metadata from Gradio's cached filepath for the selected image."""
    if not image_path:
        return ""

    path = Path(image_path)
    if not path.is_file():
        return '<div class="nx-metadata-empty">Görüntü dosyası bulunamadı.</div>'

    try:
        with Image.open(path) as image:
            width, height = image.size
            image_format = image.format or path.suffix.lstrip(".").upper()
        size_bytes = path.stat().st_size
    except (OSError, ValueError) as error:
        return f'<div class="nx-metadata-empty">Görüntü bilgileri okunamadı: {html.escape(str(error))}</div>'

    if size_bytes < 1024 * 1024:
        size_label = f"{size_bytes / 1024:.1f} KB"
    else:
        size_label = f"{size_bytes / (1024 * 1024):.2f} MB"

    fields = (
        ("Dosya adı", path.name),
        ("Çözünürlük", f"{width} × {height}"),
        ("Format", image_format.upper()),
        ("Boyut", size_label),
    )
    values = "".join(
        f'<div class="nx-meta-item"><span>{label}</span><strong title="{html.escape(value, quote=True)}">{html.escape(value)}</strong></div>'
        for label, value in fields
    )
    return f'<div class="nx-metadata-grid">{values}</div>'


MODULE_HEADING_ICONS = {
    MODULE_PHOTO: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>',
    MODULE_OBJECT: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7V5a2 2 0 0 1 2-2h2m10 0h2a2 2 0 0 1 2 2v2m0 10v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2"/><rect x="7" y="7" width="10" height="10" rx="1"/></svg>',
    MODULE_VIDEO: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2" y="6" width="20" height="12" rx="3"/><path d="m10 9 6 3-6 3z"/></svg>',
    MODULE_CAMERA: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
}


def _module_heading(module: str) -> str:
    icon = MODULE_HEADING_ICONS[module]
    return (
        f'<div class="nx-panel-heading compact"><span class="nx-module-icon" aria-hidden="true">{icon}</span>'
        f'<div><span class="nx-panel-title">{html.escape(module)}</span>'
        '</div></div>'
    )


def _module_history(selected: str, histories: dict | None) -> list[dict[str, str]]:
    profile = ASSISTANT_PROFILES.get(selected, ASSISTANT_PROFILES[MODULE_PHOTO])
    stored = (histories or {}).get(selected)
    if stored:
        return list(stored)
    return [{"role": "assistant", "content": profile["greeting"]}]


def show_module(selected: str, histories: dict | None = None):
    profile = ASSISTANT_PROFILES.get(selected, ASSISTANT_PROFILES[MODULE_PHOTO])
    panel_updates = [gr.update(visible=(selected == module)) for module in MODULES]
    heading = (
        '<div class="nx-assistant-heading">'
        '<span class="nx-assistant-orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v3M9 3h6"/><rect x="3.5" y="7" width="17" height="13" rx="4"/><path d="M8 12h.01M16 12h.01M8 16h8"/></svg></span><div>'
        f'<strong>{html.escape(profile["title"])}</strong>'
        '</div></div>'
    )
    prompt_updates = [gr.update(value=prompt) for prompt in profile["prompts"]]
    return [
        *panel_updates,
        heading,
        *prompt_updates,
        gr.update(value=_module_history(selected, histories)),
        gr.update(value="", placeholder=profile["placeholder"]),
        gr.update(file_types=["video"] if selected == MODULE_VIDEO else ["image"]),
    ]


def choose_prompt(selected: str, prompt_index: int) -> str:
    prompts = ASSISTANT_PROFILES.get(selected, ASSISTANT_PROFILES[MODULE_PHOTO])["prompts"]
    return prompts[prompt_index]


def submit_analysis(selected, question, photo_image, object_image, video_file, camera_image, histories):
    """Route the single assistant prompt to the currently selected module."""
    prompt = "" if question is None else str(question)
    histories = dict(histories or {})
    history = _module_history(selected, histories)

    if selected == MODULE_VIDEO:
        result = check_video(video_file, prompt)
        title = "Video Analizi"
    else:
        image_by_module = {
            MODULE_PHOTO: (photo_image, "Görüntü analizi"),
            MODULE_OBJECT: (object_image, "Nesne tespiti"),
            MODULE_CAMERA: (camera_image, "Canlı kamera görüntüsü"),
        }
        image, title = image_by_module.get(selected, (photo_image, "Görüntü analizi"))
        result = handle_image_request(image, prompt, title)

    history.extend([
        {"role": "user", "content": prompt or "(Boş mesaj)"},
        {"role": "assistant", "content": result},
    ])
    histories[selected] = history
    return history, "", histories


def attach_assistant_file(selected, uploaded_file):
    """Place an assistant attachment into the selected module's existing input."""
    keep = gr.update()
    image_value = gr.update(value=uploaded_file) if uploaded_file and selected != MODULE_VIDEO else keep
    video_value = gr.update(value=uploaded_file) if uploaded_file and selected == MODULE_VIDEO else keep
    if selected == MODULE_OBJECT:
        return keep, image_value, video_value, keep
    if selected == MODULE_CAMERA:
        return keep, keep, video_value, image_value
    if selected == MODULE_VIDEO:
        return keep, keep, video_value, keep
    return image_value, keep, video_value, keep


css = r"""
:root, html[data-theme="dark"] {
  color-scheme: dark;
  --nx-bg:#050B10; --nx-header:#0B1D27; --nx-panel:#0B1D27; --nx-panel-raised:#132D38; --nx-panel-soft:#102630;
  --nx-border:#344A4A; --nx-border-strong:#465A58; --nx-text:#F1F3F1; --nx-muted:#AAB5B7;
  --nx-subtle:#819093; --nx-accent:#858B4B; --nx-accent-light:#A3A96A; --nx-accent-dark:#626837; --nx-accent-strong:#A3A96A;
  --nx-accent-soft:rgba(163,169,106,.18); --nx-input:#0B1D27; --nx-shadow:0 14px 34px rgba(0,0,0,.20);
  --nx-nav-item:transparent; --nx-nav-hover:#132D38; --nx-nav-active:#C8102E; --nx-nav-active-text:#FFFFFF; --nx-nav-border:#DF1639; --nx-nav-marker:#FF7A82;
  --nx-user-bubble:#132D38; --nx-user-text:#F1F3F1; --nx-assistant-bubble:#31372A; --nx-accent-ink:#050B10;
  --nx-primary-button:#C8102E; --nx-primary-button-hover:#E0183A; --nx-primary-dark:#970E23; --nx-link:#D7D9A2;
  --nx-error:#ffb4ab; --nx-error-bg:#3a2025; --nx-error-border:#744047;
  --nx-font-caption:12px; --nx-font-body:14px; --nx-font-title:20px;
}
html[data-theme="light"] {
  color-scheme:light;
  --nx-bg:#F3F1E9; --nx-header:#FFFFFF; --nx-panel:#FFFFFF; --nx-panel-raised:#FFFFFF; --nx-panel-soft:#F7F6F1;
  --nx-border:#C5C8BA; --nx-border-strong:#AEB3A6; --nx-text:#172433; --nx-muted:#394957; --nx-card-text:#243442;
  --nx-subtle:#596671; --nx-accent:#72783F; --nx-accent-light:#E7E8D9; --nx-accent-dark:#464B25; --nx-accent-strong:#59602F;
  --nx-accent-soft:rgba(114,120,63,.14); --nx-input:#F7F6F1; --nx-shadow:0 12px 30px rgba(16,37,54,.06);
  --nx-nav-item:transparent; --nx-nav-hover:#EAE9DF; --nx-nav-active:#C8102E; --nx-nav-active-text:#FFFFFF; --nx-nav-border:#C8102E; --nx-nav-marker:#FFFFFF;
  --nx-user-bubble:#0B1D27; --nx-user-text:#FFFFFF; --nx-assistant-bubble:#E7E8D9; --nx-accent-ink:#172433;
  --nx-primary-button:#C8102E; --nx-primary-button-hover:#E0183A; --nx-primary-dark:#970E23; --nx-link:#555D2E;
  --nx-error:#8e2634; --nx-error-bg:#fff1f1; --nx-error-border:#e7b9bd;
  --nx-font-caption:12px; --nx-font-body:14px; --nx-font-title:20px;
}

.gradio-container {
  --body-background-fill:var(--nx-bg);
  --body-text-color:var(--nx-text);
  --body-text-color-subdued:var(--nx-muted);
  --background-fill-primary:var(--nx-panel);
  --background-fill-secondary:var(--nx-panel-soft);
  --background-fill-secondary-hover:var(--nx-panel-raised);
  --border-color:var(--nx-border);
  --border-color-primary:var(--nx-border);
  --border-color-accent:var(--nx-border-strong);
  --border-color-secondary:var(--nx-border);
  --border-color-accent-subdued:var(--nx-border);
  --color:var(--nx-text);
  --color-accent:var(--nx-accent-strong);
  --color-accent-base:var(--nx-accent);
  --color-accent-soft:var(--nx-accent-soft);
  --color-text-secondary:var(--nx-muted);
  --color-text-link:var(--nx-link);
  --block-background-fill:var(--nx-panel);
  --block-border-color:var(--nx-border);
  --block-info-text-color:var(--nx-muted);
  --block-label-background-fill:var(--nx-panel-soft);
  --block-label-border-color:var(--nx-border);
  --block-label-text-color:var(--nx-muted);
  --block-title-background-fill:var(--nx-panel);
  --block-title-text-color:var(--nx-text);
  --input-background-fill:var(--nx-input);
  --input-background-fill-focus:var(--nx-panel);
  --input-border-color:var(--nx-border-strong);
  --input-border-color-focus:var(--nx-accent);
  --input-placeholder-color:var(--nx-subtle);
  --checkbox-background-color:var(--nx-panel);
  --checkbox-background-color-focus:var(--nx-panel-raised);
  --checkbox-background-color-hover:var(--nx-panel-raised);
  --checkbox-background-color-selected:var(--nx-accent-strong);
  --checkbox-border-color:var(--nx-border-strong);
  --checkbox-border-color-focus:var(--nx-accent);
  --checkbox-border-color-hover:var(--nx-accent);
  --checkbox-border-color-selected:var(--nx-accent-strong);
  --checkbox-label-background-fill:var(--nx-nav-item);
  --checkbox-label-background-fill-focus:var(--nx-nav-hover);
  --checkbox-label-background-fill-hover:var(--nx-nav-hover);
  --checkbox-label-background-fill-selected:var(--nx-nav-active);
  --checkbox-label-text-color:var(--nx-text);
  --checkbox-label-text-color-selected:var(--nx-text);
  --checkbox-label-border-color:var(--nx-border);
  --checkbox-label-border-color-hover:var(--nx-border-strong);
  --checkbox-label-border-color-selected:var(--nx-nav-border);
  --button-primary-background-fill:var(--nx-primary-button);
  --button-primary-background-fill-hover:var(--nx-primary-button-hover);
  --button-primary-border-color:var(--nx-primary-button);
  --button-primary-border-color-hover:var(--nx-primary-button-hover);
  --button-primary-border-color-focus:var(--nx-accent);
  --button-primary-text-color:#fff;
  --button-primary-text-color-hover:#fff;
  --button-secondary-background-fill:var(--nx-panel-soft);
  --button-secondary-background-fill-hover:var(--nx-panel-raised);
  --button-secondary-border-color:var(--nx-border);
  --button-secondary-border-color-hover:var(--nx-border-strong);
  --button-secondary-text-color:var(--nx-muted);
  --button-secondary-text-color-hover:var(--nx-text);
  --button-cancel-background-fill:var(--nx-error-bg);
  --button-cancel-background-fill-hover:var(--nx-error-border);
  --button-cancel-border-color:var(--nx-error-border);
  --button-cancel-border-color-hover:var(--nx-error);
  --button-cancel-text-color:var(--nx-error);
  --button-cancel-shadow:none;
  --button-cancel-shadow-hover:none;
  --button-cancel-shadow-active:none;
  --link-text-color:var(--nx-link);
  --link-text-color-hover:var(--nx-accent-strong);
  --link-text-color-active:var(--nx-accent-strong);
  --link-text-color-visited:var(--nx-link);
  --error-text-color:var(--nx-error);
  --error-background-fill:var(--nx-error-bg);
  --error-border-color:var(--nx-error-border);
  --error-icon-color:var(--nx-error);
}
*,*::before,*::after { box-sizing:border-box; }
html,body,#root { width:100%;min-width:320px;min-height:100%;margin:0;background:var(--nx-bg);color:var(--nx-text);font-family:Inter,"Segoe UI",system-ui,sans-serif; }
body { overflow-x:hidden; }
.gradio-container,.gradio-container>.main { width:100%!important;max-width:none!important;min-height:100dvh!important;padding:0!important;background:var(--nx-bg)!important;color:var(--nx-text)!important; }
.gradio-container .main { padding-top:0!important; }
#nx-header { position:relative;width:min(100%,1480px);height:55px;margin:0 auto;padding:0 20px;display:flex;align-items:center;gap:18px;border-bottom:1px solid var(--nx-border);background:var(--nx-header); }
#nx-header::before { position:absolute;inset:0;z-index:0;content:"";pointer-events:none;background-image:linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong));background-repeat:no-repeat;background-size:9px 1px,1px 9px,9px 1px,1px 9px,9px 1px,1px 9px,9px 1px,1px 9px;background-position:left 7px top 7px,left 7px top 7px,right 7px top 7px,right 7px top 7px,left 7px bottom 7px,left 7px bottom 7px,right 7px bottom 7px,right 7px bottom 7px; }
#nx-header>* { position:relative;z-index:1; }
#nx-brand { display:flex;align-items:center;gap:11px;min-width:0; }
#nx-mark { width:46px;height:42px;display:grid;place-items:center;border:0;border-radius:0;background:transparent;color:var(--nx-primary-button); }
#nx-mark svg { width:32px;height:32px; }
#nx-header-separator { width:1px;height:28px;background:var(--nx-primary-button); }
#nx-header-title { display:flex;flex-direction:column;gap:2px;min-width:0;margin:0;white-space:nowrap; }
#nx-header-title strong { color:var(--nx-text);font-size:16px;font-weight:700;line-height:1.2;letter-spacing:.05px; }
#nx-header-title small { color:var(--nx-subtle);font-size:10px;font-weight:650;letter-spacing:1.1px;line-height:1.2; }
#nx-brand-text h1 { margin:0;color:var(--nx-text);font-size:21px;font-weight:800;letter-spacing:1.2px; }
#nx-brand-text p { display:none; }
#nx-header-right { display:flex;align-items:center;gap:12px;margin-left:auto; }
#nx-theme-btn { position:relative;z-index:1;width:38px;height:38px;display:grid;place-items:center;border:1px solid var(--nx-border);border-radius:9px;background:var(--nx-panel-soft);color:var(--nx-muted);cursor:pointer;transition:background .16s,border-color .16s,color .16s; }
#nx-theme-btn svg { width:18px;height:18px; }
#nx-theme-btn:hover { border-color:var(--nx-accent);color:var(--nx-text);background:var(--nx-accent-soft); }
#nx-shell { display:grid!important;grid-template-columns:minmax(0,1fr);grid-auto-rows:auto;align-items:start;gap:0!important;width:min(100%,1480px)!important;margin:0 auto!important;min-height:0;padding:2px 20px 8px!important;overflow:visible!important; }
#nx-sidebar,#nx-workspace,#nx-inspector { position:relative;min-width:0!important;border:1px solid var(--nx-border)!important;border-radius:15px!important;background:var(--nx-panel)!important;box-shadow:var(--nx-shadow)!important; }
#nx-sidebar { position:static;align-self:stretch;width:100%!important;min-width:0!important;padding:10px 12px!important;border-color:var(--nx-accent)!important;background:var(--nx-panel)!important; }
#nx-sidebar::before,#nx-workspace::before,#nx-inspector::before { position:absolute;inset:0;z-index:2;content:"";pointer-events:none;background-image:linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong));background-repeat:no-repeat;background-size:12px 1px,1px 12px,12px 1px,1px 12px,12px 1px,1px 12px,12px 1px,1px 12px;background-position:left 10px top 10px,left 10px top 10px,right 10px top 10px,right 10px top 10px,left 10px bottom 10px,left 10px bottom 10px,right 10px bottom 10px,right 10px bottom 10px; }
.nx-side-brand { position:relative;display:flex;align-items:center;justify-content:center;text-align:center;margin-bottom:9px;padding:9px 10px;color:#fff;font-size:16px;font-weight:750;letter-spacing:.8px;text-transform:uppercase;background:var(--nx-accent);border-left:3px solid var(--nx-accent-light); }
.nx-side-brand::after { position:absolute;right:10px;top:10px;width:31px;height:12px;background:repeating-linear-gradient(110deg,transparent 0 5px,var(--nx-accent-light) 5px 7px,transparent 7px 10px);content:"";opacity:.95; }
#nx-nav .wrap,#nx-nav fieldset,#nx-nav>div { display:flex!important;flex-direction:row!important;flex-wrap:wrap;gap:6px!important;border:0!important;background:transparent!important; }
#nx-nav label { position:relative;display:flex!important;flex:1 1 160px;min-width:0;align-items:center;min-height:40px;margin:0!important;padding:7px 10px!important;gap:9px;border:1px solid transparent;border-radius:8px;background:var(--nx-nav-item);color:var(--nx-text);cursor:pointer;transition:background .14s,border-color .14s,color .14s; }
#nx-nav label input { position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0;cursor:pointer; }
#nx-nav label:hover { background:var(--nx-nav-hover);color:var(--nx-text); }
#nx-nav label:has(input:checked) { border-color:var(--nx-nav-border);background:var(--nx-nav-active);color:var(--nx-nav-active-text); }
#nx-nav label:has(input:checked)::before { position:absolute;top:7px;bottom:7px;left:0;width:3px;border-radius:0 2px 2px 0;background:var(--nx-nav-marker);content:""; }
#nx-nav label:has(input:checked) .nx-nav-icon { color:inherit; }
.nx-nav-icon { z-index:1;display:inline-grid;place-items:center;flex:0 0 24px;width:24px;height:24px;color:var(--nx-accent-strong);pointer-events:none; }
.nx-nav-icon svg { width:17px;height:17px; }
.nx-nav-label-text { z-index:1;font-size:var(--nx-font-body);pointer-events:none; }
#nx-main { display:grid!important;grid-template-rows:auto minmax(0,1fr);gap:12px;min-width:0!important;width:100%!important;overflow:visible!important; }
#nx-top-row { display:grid!important;grid-template-columns:minmax(0,1.08fr) minmax(490px,1fr);align-items:stretch;gap:14px!important;min-width:0!important;width:100%!important;overflow:visible!important; }
#nx-workspace,#nx-inspector { width:100%!important;height:auto!important;min-height:0!important;padding:10px!important;overflow:visible!important; }
#nx-workspace,#nx-inspector { gap:6px!important; }
.nx-panel-heading { display:flex;align-items:center;gap:11px;margin:0 0 10px;padding-bottom:9px;border-bottom:1px solid var(--nx-border);min-width:0; }
.nx-panel-heading.compact { margin-bottom:6px;padding-bottom:5px; }
.nx-module-icon { display:grid;place-items:center;flex:0 0 38px;width:38px;height:38px;border:1px solid var(--nx-border);border-radius:9px;background:var(--nx-accent);color:var(--nx-accent-ink); }
.nx-module-icon svg { width:20px;height:20px; }
.nx-panel-heading>div { min-width:0; }
.nx-panel-title { display:block;margin:0;color:var(--nx-text);font-size:var(--nx-font-title);font-weight:700;letter-spacing:-.15px; }
.nx-preview-shell { gap:0!important;padding:6px;border:1px solid var(--nx-border);border-radius:14px;background-color:var(--nx-panel-soft); }
.nx-preview-shell .image-frame { position:relative!important; }
.nx-preview-shell .image-frame::after { position:absolute;inset:0;z-index:2;content:"";pointer-events:none;background-image:linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong)),linear-gradient(var(--nx-accent-strong),var(--nx-accent-strong));background-size:24px 3px,3px 24px,24px 3px,3px 24px,24px 3px,3px 24px,24px 3px,3px 24px;background-position:16px 16px,16px 16px,calc(100% - 40px) 16px,calc(100% - 19px) 16px,16px calc(100% - 19px),16px calc(100% - 40px),calc(100% - 40px) calc(100% - 19px),calc(100% - 19px) calc(100% - 40px);background-repeat:no-repeat; }
#nx-upload,#nx-object-upload,#nx-camera-upload { height:235px!important;min-height:235px!important;border:1px dashed var(--nx-border-strong)!important;border-radius:12px!important;background:var(--nx-input)!important; }
#nx-upload .image-container,#nx-object-upload .image-container,#nx-camera-upload .image-container { min-height:215px;border-radius:11px!important;background:var(--nx-input)!important; }
#nx-upload img,#nx-object-upload img,#nx-camera-upload img { object-fit:contain!important;max-height:235px!important; }
#nx-upload .upload-container,#nx-object-upload .upload-container,#nx-camera-upload .upload-container { border-radius:11px!important;background:var(--nx-input)!important; }
#nx-upload .image-container > .upload-container { text-align:center!important; }
#nx-video-upload { min-width:0!important;border:1px dashed var(--nx-border-strong)!important;border-radius:12px!important;background:var(--nx-input)!important; }
#nx-video-upload video { max-width:100%;object-fit:contain; }

#nx-upload .image-container > .upload-container > button.upload-container.hidden { display:none!important; }
#nx-object-upload .image-container > .upload-container > button.upload-container.hidden,#nx-camera-upload .image-container > .upload-container > button.upload-container.hidden { display:none!important; }
#nx-photo-meta,#nx-object-meta,#nx-camera-meta { margin-top:2px; }
.nx-metadata-grid { display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px; }
.nx-meta-item { min-width:0;padding:10px 11px;border:1px solid var(--nx-border);border-radius:11px;background:var(--nx-panel-soft); }
.nx-meta-item span { display:block;margin-bottom:5px;color:var(--nx-subtle);font-size:var(--nx-font-caption);letter-spacing:.1px; }
.nx-meta-item strong { display:block;overflow:hidden;color:var(--nx-muted);font-size:var(--nx-font-body);font-weight:600;text-overflow:ellipsis;white-space:nowrap; }
.nx-metadata-empty { padding:10px 2px;color:var(--nx-subtle);font-size:var(--nx-font-caption); }
.nx-assistant-heading { display:flex;align-items:center;gap:11px;margin:0 0 7px; }
.nx-assistant-orb { display:grid;place-items:center;flex:0 0 40px;width:40px;height:40px;border:1px solid var(--nx-border-strong);border-radius:9px;background:var(--nx-accent);color:var(--nx-accent-ink); }
.nx-assistant-orb svg { width:21px;height:21px; }
.nx-assistant-heading strong { display:block;color:var(--nx-text);font-size:18px;font-weight:650; }
.nx-suggestion-title { display:block;margin:0 0 6px;padding-left:8px;border-left:3px solid var(--nx-primary-button);color:var(--nx-text);font-size:var(--nx-font-caption);font-weight:700;letter-spacing:.6px; }
#nx-suggestions { display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(2,minmax(52px,1fr));align-items:stretch;gap:6px!important;margin:0 0 6px; }
#nx-suggestions>div { display:flex;min-width:0;align-items:stretch; }
#nx-suggestions button { position:relative;display:flex!important;align-items:center!important;justify-content:flex-start!important;gap:8px!important;width:100%!important;height:100%!important;min-height:52px!important;padding:8px 10px!important;border:1px solid var(--nx-border)!important;border-radius:8px!important;background:var(--nx-panel-soft)!important;color:var(--nx-muted)!important;font-family:inherit!important;font-size:13px!important;font-weight:500!important;line-height:1.3!important;text-align:left!important;white-space:normal;overflow-wrap:break-word;hyphens:none;cursor:pointer;transition:border-color .14s,background .14s,color .14s; }
#nx-suggestions button .nx-suggestion-label { display:block!important;flex:1 1 0!important;width:100%!important;max-width:100%!important;min-width:0!important;font-family:inherit!important;font-size:13px!important;font-weight:500!important;line-height:1.3!important;text-align:left!important;white-space:normal;overflow-wrap:break-word;hyphens:none; }
#nx-suggestions button::before { position:relative;top:auto;left:auto;display:block;flex:0 0 16px;flex-shrink:0;width:16px;height:16px;align-self:center;background:var(--nx-accent);content:"";transform:none;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='8'/%3E%3Cpath d='M12 2v5m0 10v5M2 12h5m10 0h5'/%3E%3C/svg%3E") center/contain no-repeat; }
.nx-suggestions>div:nth-child(4n+1) button::before { background:var(--nx-primary-button); }
.nx-suggestions>div:nth-child(4n+2) button::before { mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m12 3 9 5-9 5-9-5 9-5Z'/%3E%3Cpath d='m3 12 9 5 9-5M3 16l9 5 9-5'/%3E%3C/svg%3E"); }
.nx-suggestions>div:nth-child(4n+3) button::before { background:var(--nx-primary-button);mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M9 6h12M9 12h12M9 18h12'/%3E%3Cpath d='M4 6h.01M4 12h.01M4 18h.01'/%3E%3C/svg%3E"); }
.nx-suggestions>div:nth-child(4n) button::before { mask-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 3v18h18'/%3E%3Cpath d='M18 17V9m-5 8V5m-5 12v-4'/%3E%3C/svg%3E"); }
.nx-suggestions button:hover { border-color:var(--nx-border-strong)!important;background:var(--nx-accent-soft)!important;color:var(--nx-text)!important; }
#nx-chatbot { height:clamp(130px,20vh,180px)!important;min-height:125px!important;max-height:180px!important;overflow-y:auto!important;border:1px solid var(--nx-border)!important;border-radius:10px!important;background:var(--nx-panel-soft)!important;font-size:var(--nx-font-body)!important;line-height:1.45!important; }
#nx-chatbot .message.user { background:var(--nx-user-bubble)!important;border:1px solid var(--nx-border)!important; }
#nx-chatbot .message.user p,#nx-chatbot .message.user .prose { color:var(--nx-user-text)!important; }
#nx-chatbot .message.bot { position:relative;background:var(--nx-assistant-bubble)!important;padding-left:30px!important; }
#nx-chatbot .message.bot::before { position:absolute;top:10px;left:8px;width:16px;height:16px;content:"";background:var(--nx-accent-strong);mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='3' y='8' width='18' height='12' rx='3'/%3E%3Cpath d='M12 3v5m-4 5h.01M16 13h.01M8 17h8'/%3E%3C/svg%3E") center/contain no-repeat;pointer-events:none; }
#nx-insp-q { margin-top:0!important;border:0!important;background:transparent!important;box-shadow:none!important; }
#nx-insp-q textarea { min-height:36px!important;max-height:110px!important;padding:8px 12px!important;border:1px solid var(--nx-border-strong)!important;border-radius:8px!important;background:var(--nx-panel-soft)!important;color:var(--nx-text)!important;font-size:var(--nx-font-body)!important;box-shadow:none!important; }
#nx-insp-q textarea:hover { border-color:var(--nx-accent-strong)!important; }
#nx-insp-q textarea:focus { border-color:var(--nx-accent)!important;box-shadow:0 0 0 2px var(--nx-accent-soft)!important; }
#nx-insp-q textarea::placeholder { color:var(--nx-subtle)!important;opacity:1!important; }
#nx-composer { display:flex!important;align-items:stretch!important;gap:8px!important;margin-top:3px!important;margin-bottom:6px!important; }
#nx-attach { flex:0 0 44px!important;width:44px!important;min-width:44px!important; }
#nx-send { flex:1 1 0!important;min-width:0!important; }
#nx-send button,#nx-attach button { height:36px!important;min-height:36px!important;border:1px solid var(--nx-border)!important;border-radius:8px!important;font-size:var(--nx-font-body)!important;font-weight:650!important;transition:filter .14s,transform .14s,border-color .14s,background .14s,color .14s; }
#nx-send button { padding:0 16px!important;background:var(--nx-primary-button)!important;color:#fff!important; }
#nx-send button:hover { filter:brightness(1.08); }
#nx-send button:disabled { border-color:var(--nx-primary-dark)!important;background:var(--nx-primary-dark)!important;color:#fff!important;opacity:.78;cursor:not-allowed; }
#nx-attach button { width:44px!important;padding:0!important;border-color:var(--nx-accent-strong)!important;background:var(--nx-accent)!important;color:#fff!important;font-size:20px!important; }
#nx-attach button:hover { border-color:var(--nx-accent-light)!important;background:var(--nx-accent-light)!important;color:var(--nx-accent-ink)!important; }
#nx-attach button:disabled { border-color:var(--nx-border-strong)!important;background:var(--nx-panel-raised)!important;color:var(--nx-muted)!important;opacity:.8;cursor:not-allowed; }
#nx-workspace .nx-panel-heading { position:relative;padding:0 38px 9px 0; }
#nx-workspace .nx-panel-heading::after { position:absolute;right:0;top:12px;width:28px;height:13px;background:repeating-linear-gradient(110deg,transparent 0 5px,var(--nx-accent) 5px 7px,transparent 7px 10px);content:"";opacity:.65; }
#nx-workspace button,#nx-inspector button { font-family:inherit; }
.gradio-container button:disabled,.gradio-container [aria-disabled="true"] { color:var(--nx-muted); }
.gradio-container :focus-visible { outline:2px solid var(--nx-accent);outline-offset:2px; }
#nx-workspace .upload-container button { border-color:var(--nx-border)!important;background:var(--nx-panel-soft)!important;color:var(--nx-muted)!important; }
#nx-upload,#nx-object-upload,#nx-camera-upload { color:var(--nx-muted)!important; }
#nx-inspector,#nx-sidebar { color:var(--nx-text); }
#nx-chatbot .message p,#nx-chatbot .message .prose { color:var(--nx-muted)!important; }
#nx-chatbot .message strong { color:var(--nx-text)!important; }
html[data-theme="light"] #nx-suggestions button,html[data-theme="light"] #nx-suggestions button .nx-suggestion-label,html[data-theme="light"] #nx-chatbot .message.bot p,html[data-theme="light"] #nx-chatbot .message.bot .prose { color:var(--nx-card-text)!important; }
html[data-theme="light"] #nx-upload .image-container > .upload-container,html[data-theme="light"] #nx-upload .image-container > .upload-container * { color:#344451!important; }
html[data-theme="light"] #nx-chatbot .message.bot p,html[data-theme="light"] #nx-chatbot .message.bot .prose { color:#344451!important; }
html[data-theme="light"] #nx-insp-q textarea::placeholder { color:#4B5965!important;opacity:1!important; }
@media(max-width:1250px) { #nx-shell { grid-template-columns:minmax(0,1fr);padding:2px 15px 8px!important;gap:0!important; } #nx-sidebar { width:100%!important;min-width:0!important; } #nx-top-row { grid-template-columns:minmax(0,1.05fr) minmax(400px,1fr);gap:10px!important; } #nx-workspace,#nx-inspector { padding:12px!important; } }
@media(max-width:980px) { #nx-shell { grid-template-columns:minmax(0,1fr); } #nx-sidebar { position:static;width:auto!important;min-width:0!important;padding:11px!important; } #nx-nav label { flex:1 1 175px; } #nx-top-row { grid-template-columns:minmax(0,1fr); } #nx-workspace,#nx-inspector { padding:18px!important; } }
@media(max-width:620px) { #nx-header { display:grid;grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"brand controls" "title title";height:auto;min-height:55px;padding:8px 13px;gap:6px 10px;align-content:center; } #nx-brand { grid-area:brand;gap:9px; } #nx-header-separator { display:none; } #nx-header-title { grid-area:title;display:flex;white-space:normal; } #nx-header-title strong { font-size:11px;line-height:1.25; } #nx-header-title small { font-size:8px;letter-spacing:.9px; } #nx-header-right { grid-area:controls; } #nx-mark { width:36px;height:36px; } #nx-mark svg { width:25px;height:25px; } #nx-brand-text h1 { font-size:15px; } #nx-brand-text p { font-size:10px;letter-spacing:.2px; } #nx-theme-btn { width:35px;height:35px; } #nx-shell { gap:10px!important;padding:2px 8px 8px!important; } #nx-workspace,#nx-inspector { padding:13px!important;border-radius:15px!important; } #nx-upload,#nx-object-upload,#nx-camera-upload { height:230px!important;min-height:230px!important; } #nx-upload .image-container,#nx-object-upload .image-container,#nx-camera-upload .image-container { min-height:210px; } #nx-photo-meta,#nx-object-meta,#nx-camera-meta { margin-top:3px; } .nx-metadata-grid { grid-template-columns:1fr 1fr; } }
@media(max-height:950px) and (min-width:981px) { #nx-shell { gap:10px!important;padding-top:4px!important;padding-bottom:6px!important; } #nx-top-row { gap:10px!important; } #nx-workspace,#nx-inspector { padding:11px!important; } #nx-workspace .nx-panel-heading { margin-bottom:8px; } #nx-upload,#nx-object-upload,#nx-camera-upload { height:235px!important;min-height:235px!important; } #nx-upload .image-container,#nx-object-upload .image-container,#nx-camera-upload .image-container { min-height:215px; } #nx-upload img,#nx-object-upload img,#nx-camera-upload img { max-height:235px!important; } #nx-photo-meta,#nx-object-meta,#nx-camera-meta { margin-top:2px; } .nx-meta-item { padding:7px 8px; } #nx-inspector { gap:5px!important; } #nx-inspector .nx-assistant-heading { margin-bottom:4px; } #nx-inspector .nx-suggestion-title { margin-bottom:3px; } #nx-inspector .nx-suggestions { gap:4px!important;margin-bottom:3px; } #nx-inspector .nx-suggestions button { min-height:52px;padding-top:8px;padding-bottom:8px; } #nx-insp-q { margin-top:0!important; } #nx-insp-q textarea,#nx-send button,#nx-attach button { min-height:34px!important; } }
"""




_STARTUP_JS = r"""
(function () {
  'use strict';
  var UI_LABELS = {
    'Click to Access Webcam':'Kamerayı açmak için tıklayın',
    'grant webcam access':'Kamera erişim izni ver',
    'Upload file':'Dosya yükle',
    'Capture from camera':'Kameradan tek kare al',
    'Paste from clipboard':'Panodan yapıştır',
    'Remove Image':'Görseli kaldır',
    'Fullscreen':'Tam ekran',
    'Full screen':'Tam ekran',
    'Download':'İndir',
    'Share':'Paylaş',
    'Click to Upload':'Yüklemek için tıklayın',
    'Drop Image Here':'Görseli buraya bırakın',
    'Drop a video file here to upload':'Video dosyasını yüklemek için buraya bırakın',
    'Copy conversation':'Konuşmayı kopyala',
    'Copy message':'Mesajı kopyala',
    'Clear conversation':'Sohbeti temizle',
    'Textbox':'Mesaj yaz'
  };
  var ICONS = {
    'Görüntü Analizi': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>',
    'Nesne Tespiti': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2"/><rect x="7" y="7" width="10" height="10" rx="1"/></svg>',
    'Video Analizi': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2" y="6" width="20" height="12" rx="3"/><path d="m10 9 6 3-6 3z"/></svg>',
    'Canlı Kamera': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>'
  };
  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    var button = document.getElementById('nx-theme-btn');
    if (button) {
      button.innerHTML = theme === 'dark'
        ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"/></svg>'
        : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20.9 13A8.5 8.5 0 0 1 11 3.1 8.5 8.5 0 1 0 20.9 13z"/></svg>';
      button.setAttribute('aria-label', theme === 'dark' ? 'Açık temaya geç' : 'Koyu temaya geç');
      button.setAttribute('title', theme === 'dark' ? 'Açık temaya geç' : 'Koyu temaya geç');
      button.setAttribute('aria-pressed', String(theme === 'light'));
    }
  }
  window.nexoraiToggleTheme = function () {
    var next = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
    try { localStorage.setItem('nx-theme', next); } catch (e) {}
    applyTheme(next);
    fetch('/nx-theme', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({theme:next}),
      cache:'no-store'
    }).catch(function () {});
  };
  function syncTheme() {
    fetch('/nx-theme', {cache:'no-store'})
      .then(function (response) { return response.ok ? response.json() : null; })
      .then(function (state) {
        if (state && (state.theme === 'dark' || state.theme === 'light')) applyTheme(state.theme);
      })
      .catch(function () {});
  }
  function injectIcons() {
    document.querySelectorAll('#nx-nav label').forEach(function (label) {
      if (label.querySelector('.nx-nav-icon')) return;
      var name = label.textContent.trim();
      var icon = document.createElement('span'); icon.className = 'nx-nav-icon'; icon.innerHTML = ICONS[name] || '';
      label.insertBefore(icon, label.firstChild);
    });
  }
  function wrapSuggestionLabels() {
    document.querySelectorAll('#nx-suggestions button').forEach(function (button) {
      if (button.querySelector('.nx-suggestion-label')) return;
      var labelNodes = Array.from(button.childNodes).filter(function (node) {
        return node.nodeType === Node.TEXT_NODE && node.nodeValue.trim();
      });
      if (!labelNodes.length) return;
      var label = document.createElement('span');
      label.className = 'nx-suggestion-label';
      labelNodes.forEach(function (node) { label.appendChild(node); });
      button.appendChild(label);
    });
  }
  function translateGradioControls() {
    wrapSuggestionLabels();
    document.documentElement.lang = 'tr';
    ['#nx-upload','#nx-object-upload','#nx-camera-upload','#nx-video-upload','#nx-attach','#nx-chatbot','#nx-insp-q']
      .forEach(function (selector) {
        var root = document.querySelector(selector);
        if (!root) return;
        var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        var textNode;
        while ((textNode = walker.nextNode())) {
          var current = (textNode.nodeValue || '').trim();
          if (UI_LABELS[current]) textNode.nodeValue = textNode.nodeValue.replace(current, UI_LABELS[current]);
        }
        [root].concat(Array.prototype.slice.call(root.querySelectorAll('[aria-label],[title]')))
          .forEach(function (element) {
            ['aria-label','title'].forEach(function (attribute) {
              var value = element.getAttribute(attribute);
              if (value && UI_LABELS[value]) element.setAttribute(attribute, UI_LABELS[value]);
            });
          });
      });
    var attachment = document.querySelector('#nx-attach button');
    if (attachment) {
      attachment.setAttribute('aria-label', 'Görsel veya video ekle');
      attachment.setAttribute('title', 'Görsel veya video ekle');
    }
  }
  var initAttempts = 0;
  function init() {
    var nav = document.getElementById('nx-nav');
    var themeButton = document.getElementById('nx-theme-btn');
    var assistantReady = document.getElementById('nx-insp-q') && document.querySelector('#nx-suggestions button');
    if (!nav || !themeButton || !assistantReady) {
      if (initAttempts++ < 50) setTimeout(init, 100);
      return;
    }
    var theme = 'dark';
    try { theme = localStorage.getItem('nx-theme') || 'dark'; } catch (e) {}
    applyTheme(theme); syncTheme();
    window.setInterval(syncTheme, 1500);
    injectIcons();
    translateGradioControls();
    new MutationObserver(injectIcons).observe(nav, {childList:true,subtree:true});
    var shell = document.getElementById('nx-shell');
    if (shell) new MutationObserver(translateGradioControls).observe(shell, {childList:true,subtree:true,characterData:true});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
"""


with gr.Blocks(title="NEXORAI | Görüntü Analiz Sistemi") as demo:
    gr.HTML("""<header id="nx-header"><div id="nx-brand"><div id="nx-mark"><svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M4 26V6h6l12 14V6h6v20h-6L10 12v14H4Z" fill="#C8102E"/></svg></div><div id="nx-brand-text"><h1>NEXORAI</h1></div></div><span id="nx-header-separator" aria-hidden="true"></span><div id="nx-header-title"><strong>Kapalı Ağda Çalışan Görüntü Analiz Platformu</strong><small>OFFLINE VISION ANALYTICS PLATFORM</small></div><div id="nx-header-right"><button id="nx-theme-btn" type="button" onclick="nexoraiToggleTheme()" aria-label="Açık temaya geç" aria-pressed="false"></button></div></header>""")
    assistant_histories = gr.State({})
    with gr.Row(elem_id="nx-shell"):
        with gr.Column(elem_id="nx-main"):
            with gr.Column(elem_id="nx-sidebar"):
                gr.HTML('<div class="nx-side-brand">Çalışma Alanı</div>')
                module_nav = gr.Radio(choices=MODULES, value=MODULE_PHOTO, label=None, elem_id="nx-nav", container=False)
            with gr.Row(elem_id="nx-top-row"):
                with gr.Column(scale=1, min_width=0, elem_id="nx-workspace"):
                    with gr.Column(visible=True) as photo_panel:
                        gr.HTML(_module_heading(MODULE_PHOTO))
                        with gr.Column(elem_classes=["nx-preview-shell"]):
                            photo = gr.Image(label="Görüntü önizlemesi", show_label=False, placeholder="Analiz edilecek görüntüyü buraya yükleyin.", type="filepath", image_mode=None, sources=["upload", "webcam", "clipboard"], interactive=True, height=235, buttons=["fullscreen"], elem_id="nx-upload")
                        photo_metadata = gr.HTML(render_image_metadata(None), elem_id="nx-photo-meta")
                    with gr.Column(visible=False) as object_panel:
                        gr.HTML(_module_heading(MODULE_OBJECT))
                        with gr.Column(elem_classes=["nx-preview-shell"]):
                            object_image = gr.Image(label="Analiz edilecek görüntü", show_label=False, placeholder="Nesneleri incelemek için bir görsel yükleyin.", type="filepath", image_mode=None, sources=["upload", "webcam", "clipboard"], interactive=True, height=235, buttons=["fullscreen"], elem_id="nx-object-upload")
                        object_metadata = gr.HTML(render_image_metadata(None), elem_id="nx-object-meta")
                    with gr.Column(visible=False) as video_panel:
                        gr.HTML(_module_heading(MODULE_VIDEO))
                        with gr.Column(elem_classes=["nx-preview-shell"]):
                            video = gr.Video(label="Video dosyası", elem_id="nx-video-upload")
                    with gr.Column(visible=False) as camera_panel:
                        gr.HTML(_module_heading(MODULE_CAMERA))
                        with gr.Column(elem_classes=["nx-preview-shell"]):
                            camera_image = gr.Image(label="Kamera görüntüsü", show_label=False, placeholder="Kameradan tek kare alın veya bir görsel yükleyin.", sources=["webcam", "upload", "clipboard"], type="filepath", image_mode=None, interactive=True, height=235, buttons=["fullscreen"], elem_id="nx-camera-upload")
                        camera_metadata = gr.HTML(render_image_metadata(None), elem_id="nx-camera-meta")
                with gr.Column(scale=0, min_width=360, elem_id="nx-inspector"):
                    initial_profile = ASSISTANT_PROFILES[MODULE_PHOTO]
                    assistant_heading = gr.HTML(
                        '<div class="nx-assistant-heading"><span class="nx-assistant-orb" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v3M9 3h6"/><rect x="3.5" y="7" width="17" height="13" rx="4"/><path d="M8 12h.01M16 12h.01M8 16h8"/></svg></span><div>'
                        f'<strong>{html.escape(initial_profile["title"])}</strong>'
                        '</div></div>',
                        elem_id="nx-assistant-heading",
                    )
                    gr.HTML('<div class="nx-suggestion-title">ÖNERİLEN SORULAR</div>')
                    with gr.Column(elem_id="nx-suggestions", elem_classes=["nx-suggestions"]):
                        suggestion_buttons = [
                            gr.Button(prompt, elem_id=f"nx-suggestion-{index}", elem_classes=["nx-suggestion"])
                            for index, prompt in enumerate(initial_profile["prompts"])
                        ]
                    chat_history = gr.Chatbot(value=_module_history(MODULE_PHOTO, {}), label=None, show_label=False, height=160, elem_id="nx-chatbot", layout="bubble", autoscroll=True)
                    inspector_question = gr.Textbox(label=None, placeholder=initial_profile["placeholder"], lines=1, max_lines=4, elem_id="nx-insp-q", container=False)
                    with gr.Row(elem_id="nx-composer"):
                        assistant_attachment = gr.UploadButton("＋", file_types=["image"], file_count="single", type="filepath", elem_id="nx-attach")
                        send_button = gr.Button("Gönder  ➤", variant="primary", elem_id="nx-send")
    module_panels = [photo_panel, object_panel, video_panel, camera_panel]
    module_nav.change(
        fn=show_module,
        inputs=[module_nav, assistant_histories],
        outputs=[*module_panels, assistant_heading, *suggestion_buttons, chat_history, inspector_question, assistant_attachment],
        show_progress="hidden",
    )
    analysis_inputs = [module_nav, inspector_question, photo, object_image, video, camera_image, assistant_histories]
    analysis_outputs = [chat_history, inspector_question, assistant_histories]
    send_button.click(fn=submit_analysis, inputs=analysis_inputs, outputs=analysis_outputs, show_progress="minimal")
    inspector_question.submit(fn=submit_analysis, inputs=analysis_inputs, outputs=analysis_outputs, show_progress="minimal")
    for prompt_index, prompt_button in enumerate(suggestion_buttons):
        prompt_button.click(
            fn=partial(choose_prompt, prompt_index=prompt_index),
            inputs=module_nav,
            outputs=inspector_question,
            show_progress="hidden",
        )
    assistant_attachment.upload(fn=attach_assistant_file, inputs=[module_nav, assistant_attachment], outputs=[photo, object_image, video, camera_image], show_progress="hidden")
    photo.change(fn=render_image_metadata, inputs=photo, outputs=photo_metadata, show_progress="hidden")
    object_image.change(fn=render_image_metadata, inputs=object_image, outputs=object_metadata, show_progress="hidden")
    camera_image.change(fn=render_image_metadata, inputs=camera_image, outputs=camera_metadata, show_progress="hidden")

_shared_theme = "dark"


def _get_shared_theme():
    return {"theme": _shared_theme}


def _set_shared_theme(payload: dict):
    global _shared_theme
    requested = payload.get("theme")
    if requested in {"dark", "light"}:
        _shared_theme = requested
    return {"theme": _shared_theme}


demo.app.add_api_route("/nx-theme", _get_shared_theme, methods=["GET"], include_in_schema=False)
demo.app.add_api_route("/nx-theme", _set_shared_theme, methods=["POST"], include_in_schema=False)


def launch_interface(**kwargs):
    """Web arayüzünü yerel olarak başlatır."""
    options = {
        "share": False,
        "show_error": True,
        "footer_links": [],
        "run_history": False,
        "server_name": "127.0.0.1",
        "server_port": 7870,
        "theme": APP_THEME,
        "i18n": GRADIO_I18N,
        "css": css,
        "js": _STARTUP_JS,
        "_app": demo.app,
    }
    options.update(kwargs)
    options["server_name"] = "127.0.0.1"
    options["server_port"] = 7870
    return demo.launch(**options)


if __name__ == "__main__":
    launch_interface()
