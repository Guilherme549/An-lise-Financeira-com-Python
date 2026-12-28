# Análise Financeira com Python — ClearBank

Projeto final do módulo de **Análise Financeira com Python**. O objetivo é construir um pipeline completo para leitura, validação, limpeza, agregação mensal, detecção de transações suspeitas e exportação de relatórios financeiros a partir do arquivo `transacoes.csv` da fintech fictícia **ClearBank**.

## Estrutura do Repositório

```text
.
├── desafio-final.ipynb   # Notebook principal (com todas as células executadas e saídas salvas)
├── transacoes.csv        # Base de dados de exemplo (18 registros válidos, 7 inválidos e 3 suspeitos)
├── relatorio.json        # Relatório financeiro exportado em JSON pela execução do notebook
├── analise_pandas.py     # Requisito Opcional 1: análise alternativa com pandas + validação comparativa
├── grafico.png           # Requisito Opcional 2: gráfico gerado com matplotlib
└── README.md             # Documentação do projeto
```

## Funcionalidades Implementadas

### Requisitos Obrigatórios
- **Leitura nativa de CSV (`csv.DictReader`)**: leitura estruturada sem dependência de bibliotecas externas, com tratamento para arquivo ausente (`FileNotFoundError`).
- **Validação e limpeza de dados**: descarte silencioso de linhas com `id` vazio/não numérico ou duplicado, `cliente_id` vazio, `data` fora do padrão `AAAA-MM-DD`, `tipo` diferente de `credito`/`debito` e `valor` não numérico ou `<= 0`.
- **Organização modular em funções**: responsabilidades separadas entre leitura, validação, cálculo de período, geração de métricas, exportação JSON e exibição formatada.
- **Manipulação de datas (`datetime`)**: conversão via `strptime`, agrupamento mensal (`AAAA-MM`) e cálculo do intervalo de dias entre a transação mais antiga e a mais recente.
- **Métricas mensais**: quantidade de transações, total de crédito, total de débito, saldo mensal (`crédito - débito`), valor médio, maior valor e menor valor.
- **Detecção de transações suspeitas**: sinalização automática de qualquer transação acima de `LIMITE_SUSPEITO = 10000.00`.
- **Exportação JSON**: geração do arquivo `relatorio.json` formatado (`indent=2`, `ensure_ascii=False`).
- **Relatório formatado no terminal**: separadores visuais, valores no padrão monetário brasileiro (`R$ 1.234,56`), resumo da limpeza e período analisado.

### Requisitos Opcionais
- **RO1 — Análise com `pandas`**: implementada em `analise_pandas.py` (e executada também no notebook), usando `pd.read_csv()` e `groupby` para validar igualdade com a solução nativa.
- **RO2 — Visualização com `matplotlib`**: geração do arquivo `grafico.png` com créditos e débitos empilhados por mês e evolução do saldo mensal.

## Como Executar

### Google Colab
1. Faça o upload de `desafio-final.ipynb` e `transacoes.csv` (e opcionalmente `analise_pandas.py`) para o Google Colab.
2. Execute todas as células em ordem (**Ambiente de execução → Executar tudo**).

### Ambiente Local (Python 3.10+)
1. Certifique-se de ter o Python 3.10+ instalado. Para executar também os requisitos opcionais, instale:
   ```bash
   pip install pandas matplotlib jupyter
   ```
2. Abra o notebook `desafio-final.ipynb` no Jupyter Notebook ou VS Code e execute todas as células em ordem.
3. Para rodar separadamente a comparação com `pandas`:
   ```bash
   python3 analise_pandas.py
   ```

## Saídas Geradas
- **Relatório no terminal**: resumo da limpeza, período analisado, métricas mensais e lista de transações suspeitas.
- **`relatorio.json`**: resumo estruturado contendo data de geração, totais de linhas válidas/inválidas, período, métricas mensais e transações suspeitas.
- **`grafico.png`**: visualização gráfica dos créditos, débitos e saldo mensal.
