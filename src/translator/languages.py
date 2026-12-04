NLLB_LANGUAGES = {
    "es": "spa_Latn",
    "ko": "kor_Hang",
    "ja": "jpn_Jpan",
    "hi": "hin_Deva",
}

SUPPORTED_LANGUAGES = tuple(NLLB_LANGUAGES.keys())


def get_nllb_code(language: str) -> str:
    """Obtiene el código NLLB correspondiente a un idioma."""
    if language not in NLLB_LANGUAGES:
        available = ", ".join(SUPPORTED_LANGUAGES)
        raise ValueError(
            f"Idioma no compatible: {language}. "
            f"Idiomas disponibles: {available}"
        )

    return NLLB_LANGUAGES[language]
