import logging
import os
import sys
import time

from dotenv import load_dotenv

from src.cliente import chamar_llm, criar_cliente
from src.config import carregar_configuracao
from src.entrada import ler_entrada, validar_entrada
from src.erros import ErroApp
from src.logs import configurar_logs
from src.prompt import montar_mensagens
from src.resposta import extrair_texto
from src.saida import exibir_erro, exibir_resultado

log = logging.getLogger(__name__)


def executar() -> None:
    load_dotenv()
    config = carregar_configuracao(os.environ)
    configurar_logs(config.log_level)

    descricao = validar_entrada(ler_entrada())
    log.info("Entrada validada (%d caracteres)", len(descricao))

    inicio = time.perf_counter()
    resposta = chamar_llm(criar_cliente(config), config, montar_mensagens(descricao))
    log.info("Resposta recebida em %.2fs (modelo=%s)", time.perf_counter() - inicio, config.modelo)

    exibir_resultado(extrair_texto(resposta))


def main() -> None:
    try:
        executar()
    except ErroApp as erro:
        log.error("Falha controlada: %s", type(erro).__name__)
        exibir_erro(erro)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nExecução cancelada.", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    main()