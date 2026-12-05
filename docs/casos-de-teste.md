# Casos de teste
 
Testes de situações de **sucesso e de falha** da aplicação do P0 (ferramentas para classificadores de Machine Learning a partir da descrição de um estudo em texto livre). Cada parte do programa é testada separadamente. As colunas "Resultado obtido" e "Passou?" devem ser preenchidas depois de executar cada caso.
 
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
| F1 | Entrada vazia | Pressionar Enter sem digitar nada | Mensagem clara pedindo uma descrição, sem chamar a API | [PREENCHER] | [PREENCHER] |
| F2 | Entrada fora do tema | Texto sem relação com classificadores (ex.: receita de bolo) | Resposta que indique que a entrada não é um estudo de classificação, ou aviso ao usuário | [PREENCHER] | [PREENCHER] |
| F3 | Credencial ausente | Executar sem a variável de ambiente definida | Mensagem explicando qual variável configurar, sem expor valores | [PREENCHER] | [PREENCHER] |
| F4 | Credencial inválida | Definir uma chave incorreta | Erro de autenticação tratado, com mensagem clara e sem travar | [PREENCHER] | [PREENCHER] |
| F5 | Serviço indisponível ou sem rede | Desconectar a rede ou usar URL incorreta | Erro de comunicação tratado, com mensagem clara | [PREENCHER] | [PREENCHER] |
| F6 | Tempo esgotado | Reduzir o timeout a um valor muito baixo | Mensagem de tempo esgotado, sem travar | [PREENCHER] | [PREENCHER] |
| F7 | Biblioteca inventada pelo modelo | Verificar manualmente se as bibliotecas sugeridas existem nas respostas de S1 a S3 | Registrar casos em que o modelo sugeriu algo inexistente e declarar a limitação no README | [PREENCHER] | [PREENCHER] |
 
## Testes por parte do programa
 
- **Captura da entrada:** cobre S1 e F1.
- **Carregamento da credencial:** cobre F3 e F4.
- **Preparação da solicitação:** conferir que a instrução de sistema e a descrição do usuário estão no corpo enviado.
- **Chamada ao modelo:** cobre F5 e F6.
- **Interpretação da resposta:** conferir que o programa lê o conteúdo da resposta corretamente.
- **Apresentação da saída:** cobre S4.
## Cuidado nos registros
 
Ao documentar os resultados, não cole chaves nem dados sensíveis. Os logs do programa devem guardar apenas o necessário para investigar o comportamento.
 
## Cobertura dos casos
 
Os testes automáticos ficam em `tests/test_main.py` e usam um cliente falso no lugar do LLM, então não gastam cota nem usam chave real. Para executar: `pip install -r requirements-dev.txt` e depois `pytest`.
 
| Caso | Como é testado |
| --- | --- |
| S1 | Automático (`test_s1_fluxo_completo_exibe_resposta`) e manual, com o LLM real |
| S2, S3 | Manual, com o LLM real: a qualidade da resposta não pode ser verificada por teste automático |
| S4 | Automático para a montagem da solicitação (`test_s4_solicitacao_tem_instrucao_de_sistema_e_descricao`); o formato real da resposta é conferido à mão |
| F1 | Automático (`test_f1_entrada_vazia_nao_chama_a_api`) |
| F2 | Manual, com o LLM real |
| F3 | Automático (`test_f3_credencial_ausente_informa_a_variavel`) |
| F4 | Automático (`test_erros_do_servico_geram_mensagem_clara[f4_chave_invalida]`) e manual, com uma chave incorreta |
| F5 | Automático (`[f5_sem_conexao]`) e manual, sem rede |
| F6 | Automático (`[f6_timeout]`) |
| F7 | Manual: conferir se as bibliotecas sugeridas existem |
| Extras | Serviço indisponível (503), limite de uso (429), modelo recusado (400) e resposta vazia |