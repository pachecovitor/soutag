# 🎬 Netflix Data Pipeline – Teste Técnico Analista de Dados

Este projeto implementa um **pipeline de ingestão e transformação de dados** do dataset público do Kaggle *Netflix Movies and TV Shows*.  
O objetivo é estruturar os dados em um modelo dimensional no SQLite, preparando-os para análises em ferramentas de BI.

---

## 📦 Estrutura do Projeto

```
SOUTAG_TEST/
│
├── dashboard/               # Dashboards em Power BI e material de apoio
│   ├── soutag.pbix          # Arquivo principal do Power BI
│   ├── aba_visão_geral.jpeg # Print da aba "Visão Geral"
│   ├── aba_visão_geral_filtros.jpeg  # Print da aba "Visão Geral" com filtros
│   ├── aba_análise_de_elenco.jpeg    # Print da aba "Análise de Elenco"
│   └── aba_análise_de_elenco_filtros.jpeg    # Print da aba "Análise de Elenco" com filtros
│
├── data/                    # Dados brutos
│   └── netflix_titles.csv   # Base original do Kaggle
│
├── sql/                     # Scripts SQL de criação do modelo dimensional
│   └── create_tables.sql
│
├── .gitignore               # Arquivos/dirs ignorados pelo Git
├── netflix.db               # Banco SQLite gerado pelo pipeline
├── pipeline.py              # Script principal do pipeline ETL
├── pyproject.toml           # Configuração de dependências
│
├── README.md                # Documentação principal
└── Relatorio_Final.md       # Relatório técnico da análise
```

---

## ⚙️ Pré-requisitos

- [Python 3.10+](https://www.python.org/downloads/)
- [uv](https://github.com/astral-sh/uv) como gerenciador de pacotes  
- Base de dados do Kaggle:  
  - **Opção A – Automática via API**  
    - Requer conta no [Kaggle](https://www.kaggle.com/) e configuração da API Key em `~/.kaggle/kaggle.json`  
  - **Opção B – Manual**  
    - Caso não consiga configurar a API, você pode baixar manualmente o arquivo [netflix_titles.csv](https://www.kaggle.com/datasets/shivamb/netflix-shows)  
    - Colocar o arquivo em `./data/netflix_titles.csv` antes de executar o pipeline.

---


## ▶️ Como Executar

### 1. Instalar dependências

O projeto usa **uv** e está configurado via `pyproject.toml`.  
Para instalar as dependências:

```bash
uv sync
```

Isso cria o ambiente virtual e instala os pacotes necessários (`pandas`, `kaggle`).

### 2. Baixar a base de dados

Existem **duas opções**:

- **Opção A – Automática via Kaggle API**  
  O pipeline baixa o dataset automaticamente do Kaggle na primeira execução, se não encontrar o arquivo local.

- **Opção B – Manual**  
  Baixar manualmente o arquivo [netflix_titles.csv](https://www.kaggle.com/datasets/shivamb/netflix-shows) no Kaggle  
  e colocá-lo em `./data/netflix_titles.csv`.

### 3. Executar o pipeline

```bash
uv run python pipeline.py --db ./netflix.db
```

- Se o CSV não estiver em `./data`, e a API Kaggle estiver configurada, o script fará o download automaticamente.  
- O banco `netflix.db` será criado/atualizado.

---

## 🗂️ Modelagem Dimensional

O modelo segue o padrão **estrela**, com uma tabela fato central e dimensões auxiliares.

- **Fato**
  - `fact_titles`: informações centrais sobre cada título (tipo, título, diretor, release_year, release_date, duração, rating, cast_size).

- **Dimensões**
  - `dim_date` → baseada em `release_date`
  - `dim_country`
  - `dim_genre`
  - `dim_cast`
  - `dim_rating`

- **Bridges (tabelas ponte)**
  - `bridge_titles_country`
  - `bridge_titles_genre`
  - `bridge_titles_cast`

---

## 📊 Dashboard em Power BI

O dashboard foi desenvolvido em **Power BI Desktop** e está disponível em dois formatos:  
- Arquivo `.pbix`: pode ser aberto para explorar filtros e interatividade.  
- Imagens `.jpeg`: para consulta rápida do layout e resultados.  

### Estrutura das Abas

- **Visão Geral**  
  - Métricas principais sobre lançamentos (evolução temporal, distribuição filmes × séries, países com mais títulos).  
  - KPIs agregados destacados no topo.  

- **Análise de Elenco**  
  - Indicadores relacionados a tamanho e composição do elenco.  
  - Gráficos de distribuição de `cast_size`, atores mais frequentes e ator mais diversificado.  
  - KPIs específicos sobre elenco.  

### Exemplos de Prints

- ![Visão Geral](dashboard/aba_visão_geral.jpeg)  
- ![Análise de Elenco](dashboard/aba_análise_de_elenco.jpeg)

---