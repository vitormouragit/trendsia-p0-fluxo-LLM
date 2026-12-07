from dataclasses import dataclass
from typing import Mapping

from src.erros import ConfigAusente, ConfigInvalida

VAR_CHAVE = "LLM_API_KEY"
VAR_URL = "LLM_API_URL"
VAR_MODELO = "LLM_MODEL"
VAR_TIMEOUT = "LLM_TIMEOUT"
VAR_MAX_TOKENS = "LLM_MAX_TOKENS"
VAR_TEMPERATURE = "LLM_TEMPERATURE"
VAR_LOG_LEVEL = "LOG_LEVEL"

PADRAO_TIMEOUT = 60.0
PADRAO_MAX_TOKENS = 1000
PADRAO_TEMPERATURE = 0.2
PADRAO_LOG_LEVEL = "INFO"
NIVEIS_LOG = {"DEBUG", "INFO", "WARNING", "ERROR"}


@dataclass(frozen=True)
class Config:
    chave: str
    url: str
    modelo: str
    timeout: float = PADRAO_TIMEOUT
    max_tokens: int = PADRAO_MAX_TOKENS
    temperature: float = PADRAO_TEMPERATURE
    log_level: str = PADRAO_LOG_LEVEL

    def __repr__(self) -> str:  # nunca expõe a chave em logs ou tracebacks
        return (
            f"Config(chave='***', url={self.url!r}, modelo={self.modelo!r}, "
            f"timeout={self.timeout}, max_tokens={self.max_tokens}, "
            f"temperature={self.temperature}, log_level={self.log_level!r})"
        )


def _opcional(env: Mapping[str, str], nome: str, tipo, padrao):
    bruto = (env.get(nome) or "").strip()
    if not bruto:
        return padrao
    try:
        return tipo(bruto)
    except ValueError:
        raise ConfigInvalida(f"{nome} deve ser um número válido.") from None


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

    timeout = _opcional(env, VAR_TIMEOUT, float, PADRAO_TIMEOUT)
    max_tokens = _opcional(env, VAR_MAX_TOKENS, int, PADRAO_MAX_TOKENS)
    temperature = _opcional(env, VAR_TEMPERATURE, float, PADRAO_TEMPERATURE)
    log_level = (env.get(VAR_LOG_LEVEL) or PADRAO_LOG_LEVEL).strip().upper()

    if timeout <= 0:
        raise ConfigInvalida(f"{VAR_TIMEOUT} deve ser maior que zero.")
    if max_tokens <= 0:
        raise ConfigInvalida(f"{VAR_MAX_TOKENS} deve ser um inteiro maior que zero.")
    if not 0 <= temperature <= 2:
        raise ConfigInvalida(f"{VAR_TEMPERATURE} deve estar entre 0 e 2.")
    if log_level not in NIVEIS_LOG:
        raise ConfigInvalida(f"{VAR_LOG_LEVEL} deve ser um de: {', '.join(sorted(NIVEIS_LOG))}.")

    return Config(
        valores[VAR_CHAVE], valores[VAR_URL], valores[VAR_MODELO],
        timeout, max_tokens, temperature, log_level,
    )