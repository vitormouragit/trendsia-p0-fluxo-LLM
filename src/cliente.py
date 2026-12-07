import openai

from src.config import Config
from src.erros import (
    CredencialInvalida, ErroApp, FalhaComunicacao, ServicoIndisponivel, TempoEsgotado,
)


def criar_cliente(config: Config) -> openai.OpenAI:
    return openai.OpenAI(api_key=config.chave, base_url=config.url, timeout=config.timeout)


def chamar_llm(cliente, config: Config, mensagens: list[dict]):
    """Chama o modelo e devolve o objeto de resposta bruto (sem interpretá-lo)."""
    try:
        return cliente.chat.completions.create(
            model=config.modelo,
            messages=mensagens,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )
    # APITimeoutError é subclasse de APIConnectionError: precisa vir antes.
    except openai.APITimeoutError as e:
        raise TempoEsgotado(
            f"O serviço não respondeu em {config.timeout:g}s. Tente novamente."
        ) from e
    except openai.APIConnectionError as e:
        raise FalhaComunicacao(
            "Não foi possível conectar ao serviço. Confira sua internet e LLM_API_URL."
        ) from e
    except (openai.AuthenticationError, openai.PermissionDeniedError) as e:
        raise CredencialInvalida(
            "A chave de API foi recusada. Confira LLM_API_KEY no .env."
        ) from e
    except openai.RateLimitError as e:
        raise ServicoIndisponivel(
            "Limite de uso do serviço atingido (erro 429). "
            "Aguarde alguns minutos antes de tentar de novo."
        ) from e
    except openai.InternalServerError as e:
        raise ServicoIndisponivel(
            f"O serviço está indisponível ou sobrecarregado (erro {e.status_code}). "
            "Aguarde um pouco e tente novamente."
        ) from e
    except openai.NotFoundError as e:
        raise ErroApp("Modelo ou endereço não encontrado. Confira LLM_MODEL e LLM_API_URL.") from e
    except openai.BadRequestError as e:
        if "api key" in str(e.message).lower():
            raise CredencialInvalida(
                "A chave de API foi recusada. Confira LLM_API_KEY no .env."
            ) from e
        raise ErroApp("O serviço rejeitou a solicitação (erro 400). Confira LLM_MODEL.") from e
    except openai.APIStatusError as e:
        raise ErroApp(f"O serviço recusou a solicitação (erro {e.status_code}).") from e