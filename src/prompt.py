INSTRUCAO_SISTEMA = (
    "Você ajuda estudantes a montar estudos comparativos de classificadores "
    "de Machine Learning. A partir da descrição do estudo, responda com uma "
    "lista de classificadores candidatos. Para cada um, informe: nome, uma "
    "explicação curta de por que serve ao estudo e as bibliotecas Python para "
    "usá-lo. Cite apenas bibliotecas que você tem certeza de que existem."
)


def montar_mensagens(descricao: str) -> list[dict]:
    return [
        {"role": "system", "content": INSTRUCAO_SISTEMA},
        {"role": "user", "content": descricao},
    ]