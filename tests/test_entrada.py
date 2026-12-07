import logging

import pytest

from src.entrada import ler_entrada, validar_entrada
from src.erros import EntradaVazia
from src.logs import configurar_logs


@pytest.mark.parametrize("texto", ["", "   ", "\n\t "])
def test_entrada_vazia_e_rejeitada_com_orientacao(texto):
    with pytest.raises(EntradaVazia) as e:
        validar_entrada(texto)
    assert "Quero comparar" in str(e.value)


def test_entrada_valida_remove_espacos():
    assert validar_entrada("  comparar SVM e KNN \n") == "comparar SVM e KNN"


def test_fim_de_entrada_vira_texto_vazio(monkeypatch):
    def _eof(_):
        raise EOFError
    monkeypatch.setattr("builtins.input", _eof)
    assert ler_entrada() == ""


def test_logs_de_bibliotecas_externas_ficam_em_warning():
    configurar_logs("DEBUG")
    assert logging.getLogger("openai").level == logging.WARNING
    assert logging.getLogger("httpx").level == logging.WARNING