from src.erros import RespostaInvalida, RespostaTruncada


def extrair_texto(resposta) -> str:
    try:
        escolha = resposta.choices[0]
        texto = escolha.message.content
        motivo = getattr(escolha, "finish_reason", None)
    except (AttributeError, IndexError, TypeError) as e:
        raise RespostaInvalida("O serviço devolveu uma resposta em formato inesperado.") from e
    if motivo == "length":
        raise RespostaTruncada(
            "A resposta foi cortada pelo limite de tokens. Aumente LLM_MAX_TOKENS no .env."
        )
    if not texto or not texto.strip():
        raise RespostaInvalida("O modelo devolveu uma resposta vazia. Tente reformular a descrição.")
    return texto.strip()