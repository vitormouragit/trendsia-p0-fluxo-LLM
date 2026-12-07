from unittest.mock import MagicMock

import httpx
import openai
import pytest

from src.cliente import chamar_llm
from src.config import Config
from src.erros import CredencialInvalida, FalhaComunicacao, ServicoIndisponivel, TempoEsgotado

CONFIG = Config(chave="segredo-de-teste", url="https://exemplo.com/", modelo="m")
REQ = httpx.Request("POST", "https://exemplo.com/")


def _status(codigo, classe):
    return classe("erro", response=httpx.Response(codigo, request=REQ), body=None)


def _cliente_que_falha(erro):
    cliente = MagicMock()
    cliente.chat.completions.create.side_effect = erro
    return cliente


@pytest.mark.parametrize("erro,esperado", [
    (openai.APITimeoutError(request=REQ), TempoEsgotado),
    (openai.APIConnectionError(request=REQ), FalhaComunicacao),
    (_status(401, openai.AuthenticationError), CredencialInvalida),
    (_status(429, openai.RateLimitError), ServicoIndisponivel),
    (_status(503, openai.InternalServerError), ServicoIndisponivel),
])
def test_erros_do_sdk_viram_erros_da_aplicacao(erro, esperado):
    with pytest.raises(esperado):
        chamar_llm(_cliente_que_falha(erro), CONFIG, [{"role": "user", "content": "x"}])


def test_parametros_da_config_sao_repassados():
    cliente = MagicMock()
    chamar_llm(cliente, CONFIG, [{"role": "user", "content": "x"}])
    kwargs = cliente.chat.completions.create.call_args.kwargs
    assert kwargs["max_tokens"] == CONFIG.max_tokens
    assert kwargs["temperature"] == CONFIG.temperature