from src.erros import EntradaVazia


def ler_entrada() -> str:
    return input("Descreva o seu estudo: ")


def validar_entrada(texto: str) -> str:
    texto = texto.strip()
    if not texto:
        raise EntradaVazia(
            "Nenhuma descrição informada. Escreva em poucas linhas o seu estudo, "
            "por exemplo: 'Quero comparar classificadores para detectar spam em e-mails'."
        )
    return texto

def ler_entrada() -> str:
    try:
        return input("Descreva o seu estudo: ")
    except EOFError:
        return ""