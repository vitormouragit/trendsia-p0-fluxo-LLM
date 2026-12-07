from src.erros import RespostaInvalida


def extrair_texto(resposta) -> str:
    try:
        texto = resposta.choices[0].message.content
    except (AttributeError, IndexError, TypeError) as e:
        raise RespostaInvalida("O serviço devolveu uma resposta em formato inesperado.") from e
    if not texto or not texto.strip():
        raise RespostaInvalida("O modelo devolveu uma resposta vazia. Tente reformular a descrição.")
    return texto.strip()