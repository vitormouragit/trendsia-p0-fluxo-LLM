# Casos de teste

Testes de situações de **sucesso e de falha** da aplicação do P0 (ferramentas para classificadores de Machine Learning a partir da descrição de um estudo em texto livre). Cada parte do programa é testada separadamente. As colunas "Resultado obtido" e "Passou?" devem ser preenchidas depois de executar cada caso manual.

## Casos de sucesso

| ID | Parte testada | Entrada | Resultado esperado | Resultado obtido | Passou? |
| --- | --- | --- | --- | --- | --- |
| S1 | Fluxo completo | Descrição curta e clara de um estudo (ex.: classificar e-mails como spam com poucos dados) | Lista de classificadores candidatos, cada um com explicação curta e biblioteca | [PREENCHER] | [PREENCHER] |
| S2 | Fluxo completo | Descrição longa, com várias restrições (poucos dados, desbalanceamento, necessidade de interpretabilidade) | Lista adaptada às restrições citadas | [PREENCHER] | [PREENCHER] |
| S3 | Fluxo completo | Descrição em que o tipo de dado muda (texto, imagem ou tabela) | Classificadores e bibliotecas coerentes com o tipo de dado | [PREENCHER] | [PREENCHER] |
| S4 | Apresentação da saída | Qualquer entrada válida | Saída no formato definido (nome, explicação curta, biblioteca) | [PREENCHER] | [PREENCHER] |

## Casos de falha

| ID | Situação | Como provocar | Comportamento esperado do programa | Resultado obtido | Passou? |
| --- | --- | --- | --- | --- | --- |
| F1 | Entrada vazia | Pressionar Enter sem digitar nada (ou digitar só espaços) | Mensagem clara pedindo uma descrição, sem chamar a API | [PREENCHER] | [PREENCHER] |
| F2 | Entrada fora do tema | Texto sem relação com classificadores (ex.: receita de bolo) | Resposta que indique que a entrada não é um estudo de classificação, ou aviso ao usuário | [PREENCHER] | [PREENCHER] |
| F3 | Credencial ausente | Comentar a linha `LLM_API_KEY` no `.env` e executar | Mensagem explicando qual variável configurar, sem expor valores | [PREENCHER] | [PREENCHER] |
| F4 | Credencial inválida | Definir `LLM_API_KEY=chave-invalida` no `.env` | Erro de autenticação tratado, com mensagem clara, sem traceback | [PREENCHER] | [PREENCHER] |
| F5 | Serviço indisponível ou sem rede | Desconectar a rede ou usar uma `LLM_API_URL` incorreta | Erro de comunicação tratado, com mensagem clara | [PREENCHER] | [PREENCHER] |
| F6 | Tempo esgotado | Definir `LLM_TIMEOUT=0.001` no `.env` | Mensagem de tempo esgotado, sem travar | [PREENCHER] | [PREENCHER] |
| F7 | Biblioteca inventada pelo modelo | Verificar manualmente se as bibliotecas sugeridas existem nas respostas de S1 a S3 | Registrar casos em que o modelo sugeriu algo inexistente e declarar a limitação no README | [PREENCHER] | [PREENCHER] |
| F8 | Resposta cortada pelo limite de tokens | Definir `LLM_MAX_TOKENS=20` no `.env` | Aviso para aumentar `LLM_MAX_TOKENS`, sem exibir texto incompleto como se fosse completo | [PREENCHER] | [PREENCHER] |
| F9 | Parâmetro opcional inválido | Definir `LLM_MAX_TOKENS=abc` ou `LLM_TEMPERATURE=5` no `.env` | Mensagem citando a variável inválida, sem chamar a API | [PREENCHER] | [PREENCHER] |

## Testes por parte do programa

- **Captura da entrada:** cobre S1, F1 e o fim de entrada (Ctrl+D), tratado como entrada vazia.
- **Carregamento da configuração e da credencial:** cobre F3, F4 e F9.
- **Preparação da solicitação:** conferir que a instrução de sistema e a descrição do usuário estão no corpo enviado.
- **Chamada ao modelo:** cobre F4, F5 e F6, além de limite de uso (429), indisponibilidade (503) e modelo recusado (400). Confere também que `max_tokens` e `temperature` da configuração chegam à chamada.
- **Interpretação da resposta:** conferir que o programa lê o conteúdo da resposta corretamente e rejeita resposta vazia, em formato inesperado ou cortada (F8).
- **Apresentação da saída:** cobre S4.
- **Registros (logs):** conferir que não guardam a descrição digitada, a chave nem a resposta do modelo.

## Cuidado nos registros

Ao documentar os resultados, não cole chaves nem dados sensíveis. Os logs do programa devem guardar apenas o necessário para investigar o comportamento.

## Cobertura dos casos

Os testes automáticos ficam em `tests/` (`test_main.py`, `test_cliente.py`, `test_entrada.py` e `test_resposta.py`) e usam um cliente falso no lugar do LLM, então não gastam cota nem usam chave real. Para executar: `pip install -r requirements-dev.txt` e depois `pytest`. Última execução: **39 testes passaram**.

| Caso | Como é testado |
| --- | --- |
| S1 | Automático (`test_s1_fluxo_completo_exibe_resposta`) e manual, com o LLM real |
| S2, S3 | Manual, com o LLM real: a qualidade da resposta não pode ser verificada por teste automático |
| S4 | Automático para a montagem da solicitação (`test_s4_solicitacao_tem_instrucao_de_sistema_e_descricao`); o formato real da resposta é conferido à mão |
| F1 | Automático (`test_f1_entrada_vazia_e_rejeitada`, `test_f1_entrada_vazia_nao_chama_a_api`) e manual |
| F2 | Manual, com o LLM real |
| F3 | Automático (`test_f3_credencial_ausente_informa_a_variavel`, `test_f3_credencial_ausente_no_fluxo_completo`) e manual |
| F4 | Automático (`test_erros_do_servico_geram_mensagem_clara[f4_chave_invalida]`, `[f4_chave_invalida_403]`, `[f4_chave_invalida_400_gemini]`) e manual, com uma chave incorreta |
| F5 | Automático (`[f5_sem_conexao]`) e manual, sem rede |
| F6 | Automático (`[f6_timeout]`) e manual, com timeout muito baixo |
| F7 | Manual: conferir se as bibliotecas sugeridas existem |
| F8 | Automático em `test_resposta.py` (resposta com `finish_reason` igual a `length`) e manual, com o LLM real |
| F9 | Manual |
| Extras | Serviço indisponível (503), limite de uso (429), modelo recusado (400), resposta vazia ou em formato inesperado |
| Parâmetros | Automático (`test_parametros_da_config_sao_repassados` em `test_cliente.py`): `max_tokens` e `temperature` vêm da configuração |
| Logs | Automático (`test_logs_nao_contem_entrada_chave_nem_resposta` em `test_main.py` e o teste dos logs de bibliotecas externas em `test_entrada.py`) |
| Segredo | Automático: a chave não aparece em `repr(config)` nem na saída de erro (`test_carregar_configuracao_com_tudo_definido`, `test_erro_do_servico_encerra_com_codigo_1_sem_traceback`) |