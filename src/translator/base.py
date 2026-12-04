from abc import ABC, abstractmethod
from typing import List, Union


class Translator(ABC):
    """Interfaz base para todos los motores de traducción."""

    @abstractmethod
    def translate(
        self,
        texts: Union[str, List[str]],
        src: str = "es",
        tgt: str = "ko",
        num_beams: int = 4,
    ) -> List[str]:
        """Traduce uno o varios textos y devuelve una lista de resultados."""
        pass
