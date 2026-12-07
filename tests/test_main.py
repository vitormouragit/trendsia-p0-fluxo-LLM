import logging
import os
from types import SimpleNamespace

import httpx
import openai
import pytest

import main
from src.cliente import chamar_llm
from src.config import VAR_CHAVE, VAR_MODELO, VAR_URL, Config, carregar_configuracao
from src.entrada import validar_entrada
from src.erros import (
    CredencialInvalida, ConfigAusente, EntradaVazia, ErroApp, FalhaComunicacao,
    RespostaInvalida, ServicoIndisponivel, TempoEsgotado,
)
from src.prompt import montar_mensagens
from src.resposta import extrair_texto

CHAVE_FALSA = "chave-falsa-123"
DESCRICAO = "Estudo sobre cancelamento de clientes com dados tabulares."
REQ = httpx.Request("POST", "http://teste")
CONFIG_FALSA = Config(chave=CHAVE_FALSA, url="https://exemplo.test/v1/", modelo="modelo-falso")


def resp_http(status):
    return httpx.Response(status, request=REQ)


def resposta_modelo(conteudo):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=conteudo))]
    )


def cliente_falso(resultado=None, erro=None):
    def create(**_kwargs):
        if erro is not None:
            raise erro
        return resultado

    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


@pytest.fixture
def ambiente_completo(monkeypatch):
    monkeypatch.setenv(VAR_CHAVE, CHAVE_FALSA)
    monkeypatch.setenv(VAR_URL, "https://exemplo.test/v1/")
    monkeypatch.setenv(VAR_MODELO, "modelo-falso")
    monkeypatch.setattr(main, "load_dotenv", lambda: None)  # ignora .env real


# ---------- sucesso ----------
def test_s1_fluxo_completo_exibe_resposta(ambiente_completo, monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: DESCRICAO)
    monkeypatch.setattr(
        main, "criar_cliente", lambda cfg: cliente_falso(resposta_modelo("Random Forest"))
    )

    main.executar()

    assert "Random Forest" in capsys.readouterr().out


def test_s4_solicitacao_tem_instrucao_de_sistema_e_descricao():
    msgs = montar_mensagens(DESCRICAO)
    assert msgs[0]["role"] == "system"
    assert msgs[1] == {"role": "user", "content": DESCRICAO}


def test_chamar_llm_devolve_a_resposta_bruta():
    r = resposta_modelo("Lista de classificadores")
    assert chamar_llm(cliente_falso(resultado=r), CONFIG_FALSA, []) is r
    assert extrair_texto(r) == "Lista de classificadores"


def test_carregar_configuracao_com_tudo_definido(ambiente_completo):
    cfg = carregar_configuracao(os.environ)
    assert cfg.modelo == "modelo-falso"
    assert CHAVE_FALSA not in repr(cfg)  # a chave não vaza em logs


# ---------- falhas ----------
@pytest.mark.parametrize("texto", ["", "   ", "\n\t"])
def test_f1_entrada_vazia_e_rejeitada(texto):
    with pytest.raises(EntradaVazia):
        validar_entrada(texto)


def test_f1_entrada_vazia_nao_chama_a_api(ambiente_completo, monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "   ")

    def nao_deve_ser_chamado(cfg):
        raise AssertionError("a API não deveria ser chamada com entrada vazia")

    monkeypatch.setattr(main, "criar_cliente", nao_deve_ser_chamado)

    with pytest.raises(SystemExit) as excecao:
        main.main()

    assert excecao.value.code == 1
    assert "Nenhuma descrição" in capsys.readouterr().err


def test_f3_credencial_ausente_informa_a_variavel():
    env = {VAR_URL: "https://exemplo.test/v1/", VAR_MODELO: "modelo-falso"}
    with pytest.raises(ConfigAusente, match=VAR_CHAVE):
        carregar_configuracao(env)


def test_f3_credencial_ausente_no_fluxo_completo(monkeypatch, capsys):
    monkeypatch.setattr(main, "load_dotenv", lambda: None)
    monkeypatch.delenv(VAR_CHAVE, raising=False)
    monkeypatch.setenv(VAR_URL, "https://exemplo.test/v1/")
    monkeypatch.setenv(VAR_MODELO, "modelo-falso")
    monkeypatch.setattr("builtins.input", lambda _: DESCRICAO)

    with pytest.raises(SystemExit) as excecao:
        main.main()

    assert excecao.value.code == 1
    assert VAR_CHAVE in capsys.readouterr().err


CASOS_DE_ERRO = [
    ("f4_chave_invalida",
     openai.AuthenticationError("x", response=resp_http(401), body=None),
     CredencialInvalida, "chave de API foi recusada"),
    ("f4_chave_invalida_403",
     openai.PermissionDeniedError("x", response=resp_http(403), body=None),
     CredencialInvalida, "chave de API foi recusada"),
    ("f4_chave_invalida_400_gemini",
     openai.BadRequestError("API key not valid", response=resp_http(400), body=None),
     CredencialInvalida, "chave de API foi recusada"),
    ("f5_sem_conexao",
     openai.APIConnectionError(request=REQ),
     FalhaComunicacao, "Não foi possível conectar"),
    ("f6_timeout",
     openai.APITimeoutError(request=REQ),
     TempoEsgotado, "não respondeu"),
    ("servico_indisponivel_503",
     openai.InternalServerError("x", response=resp_http(503), body=None),
     ServicoIndisponivel, "indisponível ou sobrecarregado"),
    ("limite_de_uso_429",
     openai.RateLimitError("x", response=resp_http(429), body=None),
     ServicoIndisponivel, "Limite de uso"),
    ("modelo_recusado_400",
     openai.BadRequestError("modelo inexistente", response=resp_http(400), body=None),
     ErroApp, "rejeitou a solicitação"),
]


@pytest.mark.parametrize(
    "erro, excecao_esperada, trecho",
    [c[1:] for c in CASOS_DE_ERRO],
    ids=[c[0] for c in CASOS_DE_ERRO],
)
def test_erros_do_servico_geram_mensagem_clara(erro, excecao_esperada, trecho):
    cliente = cliente_falso(erro=erro)

    with pytest.raises(excecao_esperada) as e:
        chamar_llm(cliente, CONFIG_FALSA, montar_mensagens(DESCRICAO))

    assert trecho in str(e.value)
    assert "x" != str(e.value)  # mensagem própria, não a do provedor


def test_erro_do_servico_encerra_com_codigo_1_sem_traceback(
    ambiente_completo, monkeypatch, capsys
):
    monkeypatch.setattr("builtins.input", lambda _: DESCRICAO)
    erro = openai.AuthenticationError("x", response=resp_http(401), body=None)
    monkeypatch.setattr(main, "criar_cliente", lambda cfg: cliente_falso(erro=erro))

    with pytest.raises(SystemExit) as excecao:
        main.main()

    saida = capsys.readouterr()
    assert excecao.value.code == 1
    assert "chave de API foi recusada" in saida.err
    assert "Traceback" not in saida.err
    assert CHAVE_FALSA not in saida.err + saida.out


@pytest.mark.parametrize(
    "r", [resposta_modelo(None), resposta_modelo("   "), SimpleNamespace(choices=[])]
)
def test_resposta_vazia_ou_inesperada(r):
    with pytest.raises(RespostaInvalida):
        extrair_texto(r)


# ---------- registros (logs) ----------
def test_logs_nao_contem_entrada_chave_nem_resposta(ambiente_completo, monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    monkeypatch.setattr("builtins.input", lambda _: DESCRICAO)
    monkeypatch.setattr(
        main, "criar_cliente", lambda cfg: cliente_falso(resposta_modelo("Random Forest"))
    )

    main.executar()

    assert "Entrada validada" in caplog.text  # os logs existem...
    assert DESCRICAO not in caplog.text       # ...mas sem o conteúdo
    assert CHAVE_FALSA not in caplog.text
    assert "Random Forest" not in caplog.text