import os
import sys

from dotenv import load_dotenv

from src.cliente import chamar_llm, criar_cliente
from src.config import carregar_configuracao
from src.entrada import ler_entrada, validar_entrada
from src.erros import ErroApp
from src.prompt import montar_mensagens
from src.resposta import extrair_texto
from src.saida import exibir_erro, exibir_resultado


def executar() -> None:
    load_dotenv()
    descricao = validar_entrada(ler_entrada())
    config = carregar_configuracao(os.environ)
    resposta = chamar_llm(criar_cliente(config), config.modelo, montar_mensagens(descricao))
    exibir_resultado(extrair_texto(resposta))


def main() -> None:
    try:
        executar()
    except ErroApp as erro:
        exibir_erro(erro)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nExecução cancelada.", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    main()