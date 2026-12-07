from dataclasses import dataclass
from typing import Mapping

from src.erros import ConfigAusente

VAR_CHAVE = "LLM_API_KEY"
VAR_URL = "LLM_API_URL"
VAR_MODELO = "LLM_MODEL"


@dataclass(frozen=True)
class Config:
    chave: str
    url: str
    modelo: str

    def __repr__(self) -> str:  # nunca expõe a chave em logs ou tracebacks
        return f"Config(chave='***', url={self.url!r}, modelo={self.modelo!r})"


def carregar_configuracao(env: Mapping[str, str]) -> Config:
    valores = {nome: (env.get(nome) or "").strip() for nome in (VAR_CHAVE, VAR_URL, VAR_MODELO)}
    faltando = [nome for nome, valor in valores.items() if not valor]
    if faltando:
        raise ConfigAusente(
            f"Configuração ausente: {', '.join(faltando)}. "
            "Copie o .env.example para .env e preencha os valores."
        )
    if not valores[VAR_URL].startswith(("http://", "https://")):
        raise ConfigAusente(f"{VAR_URL} deve começar com http:// ou https://.")
    return Config(valores[VAR_CHAVE], valores[VAR_URL], valores[VAR_MODELO])