import sys


def exibir_resultado(texto: str) -> None:
    print("\n" + texto)


def exibir_erro(erro: Exception) -> None:
    print(f"Erro: {erro}", file=sys.stderr)