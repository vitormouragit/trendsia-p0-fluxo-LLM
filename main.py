"""P0 - Nível Básico.

Recebe a descrição de um estudo comparativo de classificadores de Machine
Learning pelo terminal, envia ao LLM (Gemini, via API compatível com a da
OpenAI) e mostra a resposta: lista de classificadores candidatos, cada um com
explicação curta e as bibliotecas Python para usá-lo.
"""

import os
import sys

import openai
from dotenv import load_dotenv

# Lê o arquivo .env (se existir). A chave nunca fica no código.
load_dotenv()

VAR_CHAVE = "LLM_API_KEY"
VAR_URL = "LLM_API_URL"
VAR_MODELO = "LLM_MODEL"

INSTRUCAO_SISTEMA = (
    "Você ajuda estudantes a montar estudos comparativos de classificadores "
    "de Machine Learning. A partir da descrição do estudo, responda com uma "
    "lista de classificadores candidatos. Para cada um, informe: nome, uma "
    "explicação curta de por que serve ao estudo e as bibliotecas Python para "
    "usá-lo. Cite apenas bibliotecas que você tem certeza de que existem."
)

TEMPERATURA = 0.2  # baixa, para respostas mais estáveis
TIMEOUT_SEGUNDOS = 60


def ler_entrada() -> str:
    """Lê a descrição do estudo pelo terminal."""
    return input("Descreva o seu estudo: ").strip()


def carregar_configuracao() -> dict:
    """Carrega chave, URL e modelo das variáveis de ambiente."""
    config = {
        "chave": os.getenv(VAR_CHAVE),
        "url": os.getenv(VAR_URL),
        "modelo": os.getenv(VAR_MODELO),
    }
    nomes = {"chave": VAR_CHAVE, "url": VAR_URL, "modelo": VAR_MODELO}
    faltando = [nomes[campo] for campo, valor in config.items() if not valor]
    if faltando:
        sys.exit(f"Variáveis de ambiente ausentes: {', '.join(faltando)}. Veja o .env.example.")
    return config


def criar_cliente(config: dict) -> openai.OpenAI:
    """Cria o cliente da API apontando para o endereço do provedor."""
    return openai.OpenAI(
        api_key=config["chave"],
        base_url=config["url"],
        timeout=TIMEOUT_SEGUNDOS,
    )


def montar_mensagens(descricao: str) -> list:
    """Monta as mensagens enviadas ao modelo."""
    return [
        {"role": "system", "content": INSTRUCAO_SISTEMA},
        {"role": "user", "content": descricao},
    ]


def chamar_llm(cliente: openai.OpenAI, modelo: str, mensagens: list) -> str:
    """Envia a solicitação ao modelo e devolve o texto da resposta."""
    try:
        resposta = cliente.chat.completions.create(
            model=modelo,
            messages=mensagens,
            temperature=TEMPERATURA,
        )
    except openai.AuthenticationError:
        sys.exit("Chave de API inválida ou sem permissão. Confira LLM_API_KEY.")
    except openai.APITimeoutError:
        sys.exit("Tempo esgotado ao esperar o serviço. Tente novamente.")
    except openai.APIConnectionError:
        sys.exit("Não foi possível conectar ao serviço. Confira a rede e LLM_API_URL.")
    except openai.APIStatusError as erro:
        if erro.status_code == 429 or erro.status_code >= 500:
            sys.exit(
                f"O serviço está indisponível ou sobrecarregado (erro {erro.status_code}). "
                "Aguarde um pouco e tente novamente."
            )
        sys.exit(
            f"O serviço recusou a solicitação (erro {erro.status_code}): {erro.message}\n"
            "Confira LLM_API_KEY, LLM_API_URL e LLM_MODEL no .env."
        )

    texto = resposta.choices[0].message.content
    if not texto:
        sys.exit("O modelo devolveu uma resposta vazia.")
    return texto


def main() -> None:
    descricao = ler_entrada()
    if not descricao:
        sys.exit("Nenhuma descrição informada.")

    config = carregar_configuracao()
    cliente = criar_cliente(config)
    mensagens = montar_mensagens(descricao)
    print("\n" + chamar_llm(cliente, config["modelo"], mensagens))


if __name__ == "__main__":
    main()