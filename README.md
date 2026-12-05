# P0 — Ferramentas para estudos comparativos de classificadores de Machine Learning

Aplicação em Python, executada no terminal, que recebe a **descrição em texto livre** de um estudo comparativo de classificadores de Machine Learning e usa um LLM para devolver uma **lista de classificadores candidatos**, cada um com uma explicação curta e as bibliotecas Python para utilizá-lo.

Projeto individual do P0 (primeiro fluxo com LLM). Estado atual: **nível Básico**.

## O problema

Um estudante que realiza um estudo comparativo entre classificadores de Machine Learning precisa transformar a **descrição textual do seu estudo** em uma **lista organizada de classificadores candidatos e das ferramentas (bibliotecas) para utilizá-los**, porque atualmente enfrenta a dificuldade de buscar essas ferramentas em documentações dispersas.

- **Quem tem a necessidade:** o próprio autor, em estudos de comparação entre classificadores.
- **Entrada:** descrição do estudo em texto livre (tipo de dados, objetivo, restrições).
- **Saída:** lista de classificadores candidatos, cada um com explicação curta e bibliotecas Python.
- **Por que um LLM:** a entrada é linguagem livre e precisa ser interpretada. Uma tabela ou regra fixa não cobre a variedade de descrições possíveis.
- **Fora do escopo:** o programa não executa nem compara os classificadores, apenas orienta quais ferramentas usar.

## Como funciona

1. O programa lê a descrição do estudo digitada no terminal.
2. Carrega a configuração das variáveis de ambiente.
3. Envia ao LLM uma instrução de sistema e a descrição.
4. Mostra no terminal o texto devolvido pelo modelo.

## Requisitos

- Python 3 instalado (testado com: [PREENCHER versão])
- Git
- Uma **chave de API do Gemini**, gerada no [Google AI Studio](https://aistudio.google.com). O uso pode gerar custos conforme as regras do provedor, que ficam sob responsabilidade de quem executa.

## Instalação

Os comandos abaixo são para o **PowerShell (Windows)**. Em Linux ou macOS, a ativação do ambiente virtual é `source .venv/bin/activate` e o restante é igual.

```powershell
git clone [PREENCHER endereço do repositório]
cd [PREENCHER nome da pasta]
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente, rode `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e tente de novo.

## Configuração do acesso ao LLM

O projeto usa o **Gemini**, por meio do endereço compatível com a API da OpenAI, com a biblioteca `openai`.

1. Gere uma chave de API no Google AI Studio (página "API Keys").
2. Copie o arquivo de exemplo:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Abra o `.env` e preencha:

   | Variável | O que colocar |
   | --- | --- |
   | `LLM_API_KEY` | A chave gerada no AI Studio |
   | `LLM_API_URL` | `https://generativelanguage.googleapis.com/v1beta/openai/` |
   | `LLM_MODEL` | O nome atual de um modelo do Gemini (ex.: `gemini-3.7-flash`). Os nomes mudam com o tempo, então confira na documentação do Gemini. |

**Atenção:** o arquivo `.env` contém a chave e **nunca deve ser versionado**. Ele já está no `.gitignore`.

## Execução

```powershell
python main.py
```

Quando aparecer `Descreva o seu estudo:`, digite a descrição e pressione Enter.

### Exemplo de uso

Entrada:

```
Quero comparar classificadores para prever se um cliente vai cancelar o serviço, com cerca de 2 mil linhas de dados tabulares e poucas colunas numéricas. Preciso que o resultado seja interpretável.
```

Saída esperada: uma lista de classificadores adequados ao caso (por exemplo, modelos interpretáveis para dados tabulares), cada um com explicação curta e bibliotecas Python. O texto exato varia a cada execução.

### 1. Regressão Logística (Logistic Regression)
* **Por que serve ao estudo:** É o padrão-ouro para classificação binária interpretável. Em datasets com poucas colunas numéricas, ela permite extrair coeficientes que mostram diretamente a direção e o impacto (razão de chances ou *odds ratio*) de cada variável no aumento ou redução da probabilidade de cancelamento (*churn*).
* **Bibliotecas Python:** `scikit-learn`, `statsmodels` (esta última fornece tabelas estatísticas detalhadas com valores-p e intervalos de confiança).

---


### 2. Árvore de Decisão (Decision Tree Classifier)
* **Por que serve ao estudo:** Traduz as decisões do modelo em regras lógicas condicionais simples (estruturas do tipo "SE/ENTÃO"). Você pode plotar a árvore completa e visualizar claramente os pontos de corte numéricos que levam um cliente a ser classificado como provável desistente.
* **Bibliotecas Python:** `scikit-learn`.

---

### 3. Explainable Boosting Machine (EBM)
* **Por que serve ao estudo:** É um Modelo Aditivo Generalizado (GAM) moderno projetado especificamente para ser tão preciso quanto modelos complexos (como Random Forest ou XGBoost), mas 100% inteligível. Ele gera gráficos de funções que mostram exatamente como cada valor de cada variável numérica afeta a predição final, sem necessidade de aproximações externas.
* **Bibliotecas Python:** `interpret`.

---

### 4. Naive Bayes Gaussiano (Gaussian Naive Bayes)
* **Por que serve ao estudo:** Um classificador probabilístico leve e muito rápido, adequado para amostras pequenas com variáveis contínuas. A interpretabilidade vem da sua transparência matemática: é possível analisar a média e o desvio padrão de cada variável para cada classe (quem cancelou vs. quem permaneceu) e entender as probabilidades calculadas.
* **Bibliotecas Python:** `scikit-learn`.

---

### Dica para o estudo:
Para complementar a análise de interpretabilidade no seu trabalho acadêmico, você pode utilizar a biblioteca `shap` (SHAP values) sobre a Regressão Logística ou a Árvore de Decisão para demonstrar a contribuição individual de cada cliente previsto.

## Parâmetros configurados

| Parâmetro | Valor | Motivo |
| --- | --- | --- |
| Temperatura | 0.2 | Respostas mais estáveis e menos criativas |
| Tempo limite | 60 segundos | Evitar que o programa fique preso se o serviço não responder |
| Instrução de sistema | Papel de assistente para estudos de classificadores; pede nome, explicação curta e bibliotecas; pede para citar só bibliotecas que o modelo tem certeza de que existem | Definir o formato e reduzir sugestões inventadas |

## Tratamento de erros

O programa mostra uma mensagem clara, sem expor a chave nem a descrição digitada, nos seguintes casos:

- entrada vazia;
- variáveis de ambiente ausentes;
- chave de API inválida;
- tempo esgotado ou falha de conexão;
- serviço indisponível ou sobrecarregado (erros 429 e 5xx);
- recusa do serviço por configuração (por exemplo, modelo inexistente);
- resposta vazia do modelo.

## Estrutura do repositório

```
.
├── .env.example      # modelo das variáveis de ambiente (sem valores reais)
├── .gitignore        # impede o versionamento de .env, .venv/ e caches
├── README.md
├── requirements.txt  # dependências
└── main.py           # programa
```

## Limitações conhecidas

- **O modelo pode inventar bibliotecas, classes ou funções que não existem.** A instrução de sistema pede cautela, mas isso não elimina o risco. Confira sempre a documentação oficial antes de usar uma sugestão.
- As respostas **variam a cada execução** e dependem do modelo escolhido.
- O serviço externo pode ficar **indisponível ou sobrecarregado** (erro 503). O programa avisa, mas não repete a chamada além das tentativas automáticas da biblioteca.
- A descrição digitada é **enviada a um provedor externo**. Não inclua dados pessoais ou confidenciais.
- O programa faz **uma única consulta por execução**, sem histórico de conversa.
- O nome do modelo muda com o tempo, e modelos antigos podem ser descontinuados.

## Uso de ferramentas de IA no desenvolvimento

Declaro que utilizei ferramentas de IA durante o desenvolvimento deste projeto:

- **Ferramenta:** Claude (Anthropic), em conversa no claude.ai.
- **Para que foi usada:** compreender o enunciado, delimitar o problema, planejar casos de teste, a estrutura do repositório e o fluxo de commits, gerar a primeira versão do código em Python e rascunhar este README.
- **O que foi feito por mim:** [PREENCHER: escolha do problema, geração e configuração da chave, execução, testes e correções, commits e publicação.]
- **Revisão:** o código foi lido, executado e testado por mim antes de ser incorporado, e as decisões do projeto foram discutidas e confirmadas por mim.
- **Em tempo de execução:** o programa usa o LLM Gemini, descrito acima, para gerar a resposta ao usuário.

## Status e próximos passos

- [x] Nível Básico: entrada pelo terminal, chamada ao LLM, resposta exibida, credenciais fora do código, dependências declaradas.
- [ ] Nível Intermediário: separar o código em módulos e aprimorar o tratamento de erros.
- [ ] Nível Avançado: testes documentados e README completo e reprodutível.

Os casos de teste planejados estão em `docs/casos-de-teste.md`.