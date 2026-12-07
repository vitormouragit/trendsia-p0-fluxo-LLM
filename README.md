# P0 — Assistente de ferramentas para comparar classificadores de Machine Learning

Aplicação de terminal em Python que recebe a descrição, em texto livre, de um estudo comparativo de classificadores de Machine Learning e usa um LLM (Gemini, via API compatível com a da OpenAI) para devolver uma lista de classificadores adequados, com uma explicação curta de cada um e a biblioteca para utilizá-lo.

Projeto individual do P0 — Primeiro fluxo com LLM.

**Vídeo de demonstração:** <https://youtu.be/fmUrWY9Jowk>

**Tags do projeto:** `p0-basico`, `p0-intermediario`, `p0-avancado`

---

## 1. Problema escolhido

Uma pessoa que realiza um estudo comparativo de classificadores de Machine Learning precisa transformar a descrição do seu estudo (tipo de dado, tamanho, desbalanceamento, objetivo) em uma lista organizada de classificadores e das bibliotecas que permitem usá-los, porque atualmente precisa pesquisar em várias fontes para descobrir por onde começar.

## 2. Usuário ou público

Estudantes e iniciantes em ciência de dados que vão montar um estudo comparativo e ainda não conhecem bem os classificadores disponíveis nem as ferramentas para usá-los.

## 3. Por que usar um LLM

- A entrada é texto livre e variado: cada pessoa descreve o estudo de um jeito. Não há formato fixo que uma regra simples consiga interpretar.
- A saída exige adaptar a sugestão ao contexto descrito (por exemplo, dados tabulares desbalanceados pedem escolhas diferentes de um problema com imagens).
- Uma tabela fixa de "problema → classificador" não cobriria a variedade de descrições nem produziria explicações curtas sob medida.

## 4. Como a solução funciona

```
entrada (terminal) → validação → configuração → montagem da solicitação
        → chamada ao LLM (API REST) → extração do texto → saída (terminal)
```

1. O programa lê a descrição digitada pelo usuário e rejeita entrada vazia.
2. Carrega a configuração a partir de variáveis de ambiente (`.env`).
3. Monta uma solicitação com uma instrução de sistema e a descrição do usuário.
4. Envia ao LLM e valida a resposta (vazia, formato inesperado ou cortada pelo limite de tokens).
5. Exibe o resultado. Qualquer falha prevista vira uma mensagem clara e o programa encerra com código 1, sem traceback.

### Estrutura do repositório

```
.
├── main.py                 # orquestra o fluxo e trata os erros previstos
├── src/
│   ├── entrada.py          # leitura e validação da entrada
│   ├── config.py           # carregamento e validação da configuração
│   ├── prompt.py           # montagem das mensagens enviadas ao modelo
│   ├── cliente.py          # chamada ao LLM e tradução dos erros do SDK
│   ├── resposta.py         # extração e validação do texto da resposta
│   ├── saida.py            # exibição do resultado e das mensagens de erro
│   ├── erros.py            # exceções da aplicação
│   └── logs.py             # configuração dos registros
├── tests/                  # testes automáticos (sem chamada real ao LLM)
├── .env.example            # modelo de configuração (sem segredos)
├── requirements.txt        # dependências de execução, com versões fixas
├── requirements-dev.txt    # dependências de desenvolvimento (inclui o pytest)
├── pytest.ini
├── RELATORIO_EXECUCAO.md
└── README.md
```

## 5. Limites do projeto

- Execução local, pelo terminal, com um único LLM.
- Entrada e saída apenas em texto. A entrada é lida em **uma linha**; descrições com várias linhas coladas devem ser escritas em um único parágrafo.
- Fora do escopo: aplicação web, interface gráfica, banco de dados, RAG, agentes, comparação entre modelos e implantação em nuvem.

## 6. Versões utilizadas

| Item | Versão |
|---|---|
| Python | 3.11.9 (testado no Windows) |
| openai (SDK) | 3.60.0 |
| python-dotenv | 1.0.1 |
| pytest (apenas desenvolvimento) | 9.2.0 |

As versões exatas estão no `requirements.txt` (execução) e no `requirements-dev.txt` (desenvolvimento e testes).

## 7. Instalação

Pré-requisito: Python 3.11 ou superior e Git.

**Windows (PowerShell)**

```powershell
git clone <URL_DO_REPOSITORIO>
cd <PASTA_DO_REPOSITORIO>
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, execute antes `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` (vale apenas para a janela atual).

**Linux ou macOS**

```bash
git clone <URL_DO_REPOSITORIO>
cd <PASTA_DO_REPOSITORIO>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 8. Configuração do acesso ao LLM

O projeto foi desenvolvido com o **Gemini**, usando a API compatível com a da OpenAI e a biblioteca `openai`.

1. Gere uma chave de API no [Google AI Studio](https://aistudio.google.com/).
2. Copie o modelo de configuração:

   ```powershell
   copy .env.example .env      # Windows
   ```
   ```bash
   cp .env.example .env        # Linux/macOS
   ```
3. Edite o `.env` e preencha ao menos `LLM_API_KEY` e `LLM_MODEL` (use o nome atual do modelo indicado na documentação do Gemini / AI Studio).

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `LLM_API_KEY` | sim | — | Chave de API. Nunca versione o `.env`. |
| `LLM_API_URL` | sim | — | Endereço da API compatível com a da OpenAI. |
| `LLM_MODEL` | sim | — | Nome do modelo. |
| `LLM_TIMEOUT` | não | `60` | Tempo máximo de espera, em segundos. |
| `LLM_MAX_TOKENS` | não | `1000` | Limite de tokens da resposta. Aumente se a resposta vier cortada. |
| `LLM_TEMPERATURE` | não | `0.2` | Temperatura de geração, entre 0 e 2. |
| `LOG_LEVEL` | não | `INFO` | `DEBUG`, `INFO`, `WARNING` ou `ERROR`. |

Os parâmetros de geração podem ser alterados somente pelo `.env`, sem editar o código.

### Segurança

- O `.env` está no `.gitignore` e nunca deve ser enviado ao repositório. Apenas o `.env.example`, sem valores reais, é versionado.
- A chave não aparece em mensagens de erro, em logs nem na representação da configuração.
- Se uma chave for publicada por engano, revogue-a imediatamente no Google AI Studio: remover o arquivo depois não a tira do histórico do Git.

## 9. Execução

Com o ambiente virtual ativado e o `.env` preenchido:

```
python main.py
```

O programa pede a descrição do estudo; digite em uma linha e pressione Enter.

## 10. Exemplos de entrada e saída

**Entrada**

```
Descreva o seu estudo: Estudo sobre cancelamento de clientes com dados tabulares, com classes desbalanceadas (só 10% cancelam).
```

**Saída**

```
<COLE AQUI A SAÍDA REAL DA EXECUÇÃO>
```

**Exemplo de falha (entrada vazia)**

```
Descreva o seu estudo:
<COLE AQUI A MENSAGEM REAL EXIBIDA>
```

**Exemplo de falha (chave inválida)**

```
<COLE AQUI A MENSAGEM REAL EXIBIDA>
```

## 11. Registros (logs)

Os registros ajudam a entender a execução e ficam em nível configurável por `LOG_LEVEL`. Eles contêm apenas metadados: tamanho da entrada em caracteres, modelo usado, tempo da chamada e tipo de erro. **Não** contêm a chave, a descrição digitada pelo usuário nem a resposta do modelo. Os registros das bibliotecas externas (`openai`, `httpx`) são limitados ao nível `WARNING` para que nenhum conteúdo de requisição apareça, mesmo em `DEBUG`.

## 12. Testes

### Testes automáticos (simulados, sem chamada real ao LLM)

Não exigem chave nem internet. O cliente do LLM é substituído por um objeto falso. O `pytest` não faz parte das dependências de execução; instale as de desenvolvimento antes:

```
pip install -r requirements-dev.txt
pytest
```

Cobrem: validação de entrada (vazia e com espaços), carregamento e validação da configuração, montagem da solicitação, tratamento de respostas simuladas (válida, vazia, inesperada, cortada), tradução de erros simulados do serviço (credencial inválida, falha de conexão, timeout, limite de uso, indisponibilidade, modelo recusado), ausência de dados sensíveis nos logs e fluxo completo do `main`.

Resultado da última execução: **39 testes passaram**.

### Testes reais (manuais, com chamada ao LLM)

Executados à mão com `python main.py` e registrados em `RELATORIO_EXECUCAO.md`:

| Cenário | Como provocar |
|---|---|
| Entrada válida | Digitar uma descrição de estudo |
| Entrada vazia | Pressionar Enter sem digitar |
| Credencial ausente | Remover `LLM_API_KEY` do `.env` |
| Credencial inválida | Usar uma chave qualquer inválida |
| Falha de comunicação | Usar uma `LLM_API_URL` inexistente ou desligar a internet |
| Resposta cortada | Usar `LLM_MAX_TOKENS` muito baixo (por exemplo, 20) |

## 13. Limitações conhecidas

- O LLM pode sugerir bibliotecas ou classificadores de forma imprecisa ou desatualizada; a saída é um ponto de partida e deve ser conferida na documentação oficial de cada biblioteca.
- A resposta não é determinística: a mesma descrição pode gerar listas diferentes.
- A entrada é de uma linha só.
- O funcionamento depende da disponibilidade e das cotas do serviço Gemini; em caso de limite de uso, é preciso aguardar antes de tentar de novo.
- Respostas muito longas podem ser cortadas pelo limite de tokens; nesse caso o programa avisa e orienta a aumentar `LLM_MAX_TOKENS`.

## 14. Uso de IA no desenvolvimento

Ferramentas de IA foram usadas como apoio durante o desenvolvimento deste projeto, e tudo o que foi incorporado foi revisado, testado e compreendido pelo autor.

- **No funcionamento do programa:** o LLM usado em tempo de execução é o Gemini (Google AI Studio), chamado pela API compatível com a da OpenAI.
- **No desenvolvimento:** o Claude (Anthropic) foi usado como assistente de programação, principalmente no nível Avançado, para:
  - sugerir a organização da configuração (parâmetros opcionais como `LLM_TIMEOUT`, `LLM_MAX_TOKENS` e `LLM_TEMPERATURE` lidos do `.env`) e dos registros (logs) sem dados sensíveis;
  - propor e revisar testes automáticos sem chamada real ao LLM (`pytest`);
  - ajudar a interpretar falhas dos testes e a revisar o tratamento de erros;
  - redigir e revisar a documentação (este README e o `RELATORIO_EXECUCAO.md`).
- **Como foi verificado:** cada sugestão foi aplicada ao código, executada e validada com `pytest` e com execuções reais pelo terminal. Em um caso, uma sugestão aplicada de forma incompleta fez os testes falharem, e a correção foi feita a partir do resultado do `pytest`.

O detalhamento (tarefa delegada, resultado aproveitado, correções e forma de verificação) está em [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md).

## 15. Vídeo

<COLE_AQUI_O_LINK_DO_YOUTUBE_NAO_LISTADO>