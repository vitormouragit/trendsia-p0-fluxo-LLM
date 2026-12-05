"""Testes automáticos do P0.

Nenhum teste chama o LLM de verdade: o cliente da API é substituído por um
cliente falso. Assim os testes não gastam cota, não dependem de rede e não
usam nenhuma chave real.
"""

from types import SimpleNamespace

try:
    import httpx2 as httpx  # openai 3.x usa o pacote httpx2
except ImportError:
    import httpx  # openai 1.x e 2.x usam o pacote httpx
import openai
import pytest

import main

CHAVE_FALSA = "chave-falsa-123"
DESCRICAO = "Estudo sobre cancelamento de clientes com dados tabulares."

REQUISICAO = httpx.Request("POST", "https://exemplo.invalido/v1/chat/completions")


def resposta_http(status: int) -> httpx.Response:
    return httpx.Response(status, request=REQUISICAO)


def resposta_modelo(texto):
    """Imita o objeto que a biblioteca openai devolve em caso de sucesso."""
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=texto))])


def cliente_falso(resultado=None, erro=None):
    """Cliente que devolve `resultado` ou levanta `erro` na chamada ao modelo."""

    def create(**_kwargs):
        if erro is not None:
            raise erro
        return resultado

    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


def mensagem_de_saida(excecao: pytest.ExceptionInfo) -> str:
    """Texto passado ao sys.exit()."""
    return str(excecao.value.code)


@pytest.fixture
def ambiente_completo(monkeypatch):
    monkeypatch.setenv(main.VAR_CHAVE, CHAVE_FALSA)
    monkeypatch.setenv(main.VAR_URL, "https://exemplo.invalido/v1/")
    monkeypatch.setenv(main.VAR_MODELO, "modelo-falso")


# ---------------------------------------------------------------- S1 / S4
def test_s1_fluxo_completo_exibe_resposta(monkeypatch, capsys, ambiente_completo):
    monkeypatch.setattr("builtins.input", lambda _prompt: DESCRICAO)
    monkeypatch.setattr(main, "criar_cliente", lambda _config: cliente_falso(resposta_modelo("Random Forest")))

    main.main()

    assert "Random Forest" in capsys.readouterr().out


def test_s4_solicitacao_tem_instrucao_de_sistema_e_descricao():
    mensagens = main.montar_mensagens(DESCRICAO)

    assert mensagens[0]["role"] == "system"
    assert mensagens[1] == {"role": "user", "content": DESCRICAO}
    instrucao = mensagens[0]["content"].lower()
    for campo in ("nome", "explicação", "bibliotecas"):
        assert campo in instrucao


# ---------------------------------------------------------------------- F1
def test_f1_entrada_vazia_nao_chama_a_api(monkeypatch, ambiente_completo):
    monkeypatch.setattr("builtins.input", lambda _prompt: "   ")

    def nao_deve_chamar(_config):
        raise AssertionError("A API não deveria ser chamada com entrada vazia.")

    monkeypatch.setattr(main, "criar_cliente", nao_deve_chamar)

    with pytest.raises(SystemExit) as excecao:
        main.main()

    assert "Nenhuma descrição" in mensagem_de_saida(excecao)


# ---------------------------------------------------------------------- F3
def test_f3_credencial_ausente_informa_a_variavel(monkeypatch):
    monkeypatch.delenv(main.VAR_CHAVE, raising=False)
    monkeypatch.setenv(main.VAR_URL, "https://exemplo.invalido/v1/")
    monkeypatch.setenv(main.VAR_MODELO, "modelo-falso")

    with pytest.raises(SystemExit) as excecao:
        main.carregar_configuracao()

    assert main.VAR_CHAVE in mensagem_de_saida(excecao)


def test_carregar_configuracao_com_tudo_definido(ambiente_completo):
    config = main.carregar_configuracao()

    assert config == {
        "chave": CHAVE_FALSA,
        "url": "https://exemplo.invalido/v1/",
        "modelo": "modelo-falso",
    }


# ------------------------------------------------------------- F4, F5, F6
CASOS_DE_ERRO = [
    ("f4_chave_invalida", openai.AuthenticationError("x", response=resposta_http(401), body=None), "Chave de API inválida"),
    ("f5_sem_conexao", openai.APIConnectionError(request=REQUISICAO), "Não foi possível conectar"),
    ("f6_timeout", openai.APITimeoutError(request=REQUISICAO), "Tempo esgotado"),
    ("servico_indisponivel_503", openai.InternalServerError("x", response=resposta_http(503), body=None), "indisponível ou sobrecarregado"),
    ("limite_de_uso_429", openai.RateLimitError("x", response=resposta_http(429), body=None), "indisponível ou sobrecarregado"),
    ("modelo_recusado_400", openai.BadRequestError("modelo inexistente", response=resposta_http(400), body=None), "recusou a solicitação"),
]


@pytest.mark.parametrize("erro, trecho", [(c[1], c[2]) for c in CASOS_DE_ERRO], ids=[c[0] for c in CASOS_DE_ERRO])
def test_erros_do_servico_geram_mensagem_clara(erro, trecho):
    cliente = cliente_falso(erro=erro)

    with pytest.raises(SystemExit) as excecao:
        main.chamar_llm(cliente, "modelo-falso", main.montar_mensagens(DESCRICAO))

    mensagem = mensagem_de_saida(excecao)
    assert trecho in mensagem
    # As mensagens de erro não podem expor a chave nem a descrição digitada.
    assert CHAVE_FALSA not in mensagem
    assert DESCRICAO not in mensagem


def test_resposta_vazia_do_modelo():
    cliente = cliente_falso(resultado=resposta_modelo(None))

    with pytest.raises(SystemExit) as excecao:
        main.chamar_llm(cliente, "modelo-falso", main.montar_mensagens(DESCRICAO))

    assert "resposta vazia" in mensagem_de_saida(excecao)


def test_chamar_llm_devolve_o_texto_do_modelo():
    cliente = cliente_falso(resultado=resposta_modelo("Lista de classificadores"))

    texto = main.chamar_llm(cliente, "modelo-falso", main.montar_mensagens(DESCRICAO))

    assert texto == "Lista de classificadores"