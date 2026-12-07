import logging

BIBLIOTECAS_RUIDOSAS = ("openai", "httpx", "httpcore")


def configurar_logs(nivel: str = "INFO") -> None:
    logging.basicConfig(
        level=getattr(logging, nivel.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    for nome in BIBLIOTECAS_RUIDOSAS:
        logging.getLogger(nome).setLevel(logging.WARNING)