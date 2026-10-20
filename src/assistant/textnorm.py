def normalize_question(question: str) -> str:
    """Sorudaki baştaki, sondaki ve tekrarlanan boşlukları temizler."""
    if not isinstance(question, str):
        raise TypeError("Soru metin tipinde olmalıdır.")

    return " ".join(question.split())
