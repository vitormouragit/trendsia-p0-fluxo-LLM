from types import SimpleNamespace

import pytest

from src.erros import RespostaInvalida, RespostaTruncada
from src.resposta import extrair_texto


def _resposta(conteudo, finish_reason="stop"):
    escolha = SimpleNamespace(
        message=SimpleNamespace(content=conteudo), finish_reason=finish_reason
    )
    return SimpleNamespace(choices=[escolha])


def test_extrai_e_remove_espacos():
    assert extrair_texto(_resposta("  - SVM: ...  \n")) == "- SVM: ..."


def test_resposta_vazia_levanta_erro():
    with pytest.raises(RespostaInvalida):
        extrair_texto(_resposta("   "))


def test_resposta_sem_choices_levanta_erro():
    with pytest.raises(RespostaInvalida):
        extrair_texto(SimpleNamespace(choices=[]))


def test_resposta_cortada_pelo_limite_levanta_erro_especifico():
    with pytest.raises(RespostaTruncada) as e:
        extrair_texto(_resposta("- SVM: ...", finish_reason="length"))
    assert "LLM_MAX_TOKENS" in str(e.value)