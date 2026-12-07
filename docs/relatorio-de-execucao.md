# Relatório de execução — P0

Aplicação de terminal em Python que recebe a descrição de um estudo comparativo de classificadores de Machine Learning e usa um LLM (Gemini, via API compatível com a da OpenAI) para sugerir classificadores e bibliotecas.

Repositório: <URL_DO_REPOSITORIO> · Vídeo: <LINK_DO_VIDEO>

## 1. Evolução por nível

**Básico (`p0-basico`).** Núcleo funcional em um único `main.py`: lê a descrição pelo terminal, envia ao Gemini com o SDK `openai` e exibe a resposta. Chave e endereço ficam em variáveis de ambiente (`LLM_API_KEY`, `LLM_API_URL`, `LLM_MODEL`, lidas do `.env` com `python-dotenv`). Dependências declaradas em arquivo e repositório público no GitHub.

**Intermediário (`p0-intermediario`).** Código separado em responsabilidades dentro de `src/` (entrada, configuração, montagem da solicitação, cliente, resposta, saída e erros). Criada a hierarquia `ErroApp`, com mensagens próprias para entrada vazia, credencial ausente ou inválida, falha de comunicação, tempo esgotado e serviço indisponível. Acrescentados `.env.example`, `.gitignore` e o primeiro pull request. [CONFIRMAR: tag e PR realmente feitos.]

**Avançado (`p0-avancado`).**
- Parâmetros do modelo (`LLM_TIMEOUT`, `LLM_MAX_TOKENS`, `LLM_TEMPERATURE`) e nível de log (`LOG_LEVEL`) configuráveis pelo `.env`, com padrões e validação, sem mexer no núcleo.
- Registros simples (tamanho da entrada, modelo, duração, tipo de erro), sem chave, sem a descrição digitada e sem a resposta do modelo.
- Tratamento de resposta cortada pelo limite de tokens.
- 39 testes automáticos sem chamada real ao LLM, em `tests/`.
- Dependências separadas em `requirements.txt` (execução) e `requirements-dev.txt` (testes); versões do Python e das bibliotecas documentadas no README.
- Validação em ambiente limpo. [PREENCHER: ver seção 4.]

## 2. Decisões principais

**Decisão 1 — Usar o Gemini no terminal local, e não o LLM institucional.**
- Alternativa considerada: o LLM institucional, acessível apenas de dentro do portal Devel (contêiner Docker).
- Justificativa: o escopo do P0 é execução local pelo terminal, e o Gemini oferece uma API compatível com a da OpenAI, o que permite usar o SDK `openai` com `LLM_API_URL` configurável. Trocar de provedor passa a ser só uma mudança no `.env`.

**Decisão 2 — Traduzir os erros do SDK em exceções e mensagens próprias da aplicação.**
- Alternativa considerada: deixar as exceções do SDK subirem até o usuário.
- Justificativa: um traceback assusta o usuário e pode expor detalhes do provedor. Com `ErroApp` e subclasses, o `main` encerra com código 1 e uma orientação clara, e cada falha pode ser testada isoladamente com um cliente falso.

**Decisão 3 — Centralizar os parâmetros do modelo em uma `Config` carregada do ambiente.**
- Alternativa considerada: constantes no módulo do cliente (o timeout era lido de `os.getenv` na importação).
- Justificativa: a constante era avaliada antes de `load_dotenv()`, então o valor do `.env` era ignorado, e um valor inválido estouraria na importação, fora do tratamento de erros. Na `Config`, os valores têm padrão, são validados e podem ser alterados sem editar o código.

**Decisão 4 — Registrar apenas metadados e limitar os logs das bibliotecas externas.**
- Alternativa considerada: registrar a requisição e a resposta completas para facilitar a depuração.
- Justificativa: a descrição do estudo e a resposta do modelo são conteúdo do usuário. Em `DEBUG`, `openai` e `httpx` podem registrar o corpo da requisição, então esses loggers foram limitados a `WARNING`. Um teste automático garante que descrição, chave e resposta não aparecem nos logs.

**Decisão 5 — Dois arquivos de dependências na raiz.**
- Alternativa considerada: um único `requirements.txt` com tudo, ou um `requirements-dev.txt` dentro de `tests/`.
- Justificativa: quem só quer executar o programa não precisa do `pytest`, e quem vai rodar os testes instala `requirements-dev.txt`, que já inclui `-r requirements.txt`. Manter os dois na raiz evita arquivos duplicados e instruções ambíguas no README.

## 3. Testes e resultados

Os testes automáticos (`pytest`, 39 testes) usam um cliente falso e não fazem chamada real. Os testes reais foram executados à mão com `python main.py`. O detalhamento completo está em `CASOS_DE_TESTE.md`.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
| --- | --- | --- | --- |
| S1 — entrada válida (real) | Descrição de um estudo, ex.: cancelamento de clientes com classes desbalanceadas | Lista de classificadores com explicação curta e biblioteca | [PREENCHER] |
| S1 — fluxo completo (simulado) | Resposta simulada "Random Forest" | A resposta é exibida | Passou |
| F1 — entrada vazia | Enter, espaços ou fim de entrada (Ctrl+D) | Orientação ao usuário, sem chamar a API, código de saída 1 | Passou (automático); [PREENCHER] (manual) |
| F3 — credencial ausente | `LLM_API_KEY` removida do `.env` | Mensagem citando a variável, sem expor valores | Passou (automático); [PREENCHER] (manual) |
| F4 — credencial inválida | Chave incorreta (erros 401, 403 e 400 do Gemini simulados) | Mensagem "chave de API foi recusada", sem traceback | Passou (automático); [PREENCHER] (manual) |
| F5 — falha de comunicação | URL inválida ou sem rede | Mensagem de falha de conexão compreensível | Passou (automático); [PREENCHER] (manual) |
| F6 — tempo esgotado | `LLM_TIMEOUT=0.001` | Mensagem de tempo esgotado | Passou (automático); [PREENCHER] (manual) |
| Limite de uso e indisponibilidade | Erros 429 e 503 simulados | Mensagem própria de serviço indisponível | Passou |
| F8 — resposta cortada | `LLM_MAX_TOKENS=20` | Aviso para aumentar `LLM_MAX_TOKENS` | Passou (automático); [PREENCHER] (manual) |
| F9 — parâmetro inválido | `LLM_MAX_TOKENS=abc` | Mensagem citando a variável | [PREENCHER] (manual) |
| Teste sem chamada real | Toda a suíte `pytest` | Lógica validada sem chamar o LLM | 39 passaram |
| Proteção de segredo | `repr(config)`, mensagens de erro, logs e histórico do Git | Nenhuma credencial real aparece | Passou (automático); [PREENCHER] (busca no histórico) |
| Ambiente limpo | Clone novo, venv novo, seguindo só o README | Instala e executa sem ajuda | [PREENCHER] |

## 4. Falhas e limitações

**Falha encontrada: tratamento de erros perdido durante uma refatoração.**
- *O que aconteceu:* ao adaptar o `cliente.py` para receber a `Config` inteira, os blocos `except` que traduzem os erros do SDK foram removidos por engano (ficou só o de timeout). Ao mesmo tempo, a assinatura de `chamar_llm` mudou, e os testes antigos continuaram passando o nome do modelo.
- *Como foi identificado:* o `pytest` acusou 14 falhas em 38 testes: erros do SDK chegando crus (`AuthenticationError`, `RateLimitError` etc.) e `'str' object has no attribute 'modelo'`.
- *Como foi tratado:* os `except` foram restaurados e os testes atualizados para usar uma `Config` falsa. Um trecho esperado do caso de limite de uso (429) também foi corrigido, por divergir da mensagem real. Depois disso, os 39 testes passaram.
- *Por que não permanece:* foi corrigida. O episódio mostra o valor dos testes de erro simulado: sem eles, o usuário veria um traceback ao errar a chave.

**Outros problemas encontrados na revisão do código (corrigidos):** o timeout lido na importação antes do `load_dotenv()`, e o risco de vazar a entrada do usuário nos logs em `DEBUG` por causa das bibliotecas externas.

**Limitações que permanecem:**
- O modelo pode sugerir bibliotecas ou classificadores imprecisos ou desatualizados, e a saída precisa ser conferida na documentação oficial. [PREENCHER: se algum caso concreto de biblioteca inventada apareceu em S1 a S3, descreva aqui.]
- A resposta não é determinística.
- A entrada é lida em uma única linha.
- A validação de valores inválidos de configuração (F9) só foi testada manualmente.

**Validação em ambiente limpo:** [PREENCHER: o que foi feito (clone novo, venv novo, apenas o README), o que travou, se algo travou, e a correção realizada.]

## 5. Uso de IA no desenvolvimento

Foram registradas apenas as interações que influenciaram de forma relevante o código, os testes, a documentação ou as decisões.

| Ferramenta | Tarefa delegada | Resultado aproveitado | Correções ou alterações | Forma de verificação |
| --- | --- | --- | --- | --- |
| Claude | Propor a configuração por `.env` (timeout, tokens, temperatura, nível de log), com padrões e validação | Estrutura da `Config` e do `carregar_configuracao` | Padrões ajustados para os valores que o projeto já usava (timeout 60, temperatura 0.2); mantida a ocultação da chave no `repr` | Testes de configuração e execução real |
| Claude | Revisar o `cliente.py` e adaptar à nova `Config` | Remoção da constante de timeout lida na importação; repasse dos parâmetros à chamada | A sugestão veio com um trecho abreviado, aplicado literalmente, o que apagou os `except`; restaurados a partir do código original | `pytest` (14 falhas, depois 39 passando) |
| Claude | Escrever testes sem chamada real (cliente, resposta, entrada, logs) e reescrever o `test_main.py` | Casos com erros do SDK simulados, respostas simuladas e verificação dos logs | Nomes e tipos de exceção adaptados ao código; trecho do caso 429 corrigido | `pytest` |
| Claude | Revisar o `logs.py` e a `resposta.py` | Limitar `openai`/`httpx` a `WARNING`; tratar `EOFError`; detectar resposta cortada | Ajustes aos módulos existentes | Testes automáticos dedicados |
| Claude | Redigir o README, o `CASOS_DE_TESTE.md` e a estrutura deste relatório | Texto base e organização dos documentos | Dados reais (versões, saídas, links) preenchidos pelo autor; conteúdo conferido contra o código | Leitura contra o repositório e validação em ambiente limpo |

[COMPLETAR: se houve uso de IA nos níveis Básico e Intermediário (por exemplo, no `main.py` inicial ou na separação em `src/`), registre aqui no mesmo formato.]

O Gemini é o LLM usado em tempo de execução pela aplicação, não ferramenta de desenvolvimento.

## 6. Reflexão final

[REVISAR E REESCREVER COM SUAS PALAVRAS. Rascunho abaixo, baseado no que aconteceu no projeto.]

**Principal aprendizado:** não basta o código funcionar na minha máquina. Testes com erros simulados mostraram uma falha que eu não teria percebido executando só o caso feliz, e foi preciso ler cada trecho sugerido por IA antes de aceitá-lo.

**Competência mais desenvolvida:** C03 (integração com serviço externo por API), principalmente o tratamento de falhas de autenticação, comunicação e indisponibilidade sem expor informações sensíveis.

**O que ainda precisa melhorar:** a cobertura automática da validação da configuração (F9), a verificação das sugestões do modelo contra a documentação das bibliotecas e a leitura de entradas com mais de uma linha.