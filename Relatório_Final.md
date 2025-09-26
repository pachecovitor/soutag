# Relatório do Teste Técnico – Análise da Base Netflix

## 1. Etapas do Processo

### 1.1 Ingestão dos Dados  
A base utilizada foi a *Netflix Movies and TV Shows*, disponível no Kaggle. A ingestão foi projetada para suportar dois caminhos distintos:  
- **Download automático via API do Kaggle**, utilizando credenciais configuradas em `kaggle.json`;  
- **Download manual direto do site Kaggle**, com posicionamento do arquivo CSV em `./data/netflix_titles.csv`.  

Essa decisão garante maior flexibilidade e reprodutibilidade, permitindo executar o processo mesmo em ambientes com restrições de rede.

### 1.2 Limpeza e Padronização  
Após a ingestão, os dados passaram por uma etapa de transformação com o auxílio do **pandas**:  
- Padronização de colunas para o formato *snake_case*;  
- Normalização de textos em atributos categóricos (`type`, `rating`, `country`);  
- Conversão de `release_year` para inteiro e criação de um campo `release_date` no formato `YYYY-01-01`;  
- Conversão de `date_added` para o formato `YYYY-MM-DD`;  
- Separação da coluna `duration` em `duration_value` e `duration_unit`;  
- Cálculo de `cast_size`, representando o tamanho do elenco de cada título.  

Essas transformações visaram preparar os dados para análises robustas e escaláveis.

### 1.3 Modelagem Dimensional  
Optou-se por um **modelo dimensional em estrela**, implementado em **SQLite**, composto por:  
- **Tabela fato (`fact_titles`)**: contendo atributos principais, métricas e chaves para as dimensões;  
- **Dimensões (`dim_country`, `dim_genre`, `dim_cast`, `dim_rating`, `dim_date`)**: descrevem os atributos de referência;  
- **Tabelas bridge**: representando relacionamentos *muitos-para-muitos* (ex.: títulos × atores).  

Esse desenho foi escolhido por possibilitar análises rápidas e consistentes em ferramentas de BI, mesmo em cenários com milhões de registros.

### 1.4 Integração com Power BI  
A integração foi realizada via **ODBC**. No Power BI, as relações entre a tabela fato e as dimensões foram estabelecidas conforme a modelagem, permitindo a criação de painéis analíticos consistentes.

---

## 2. Decisões Tomadas

### 2.1 Técnicas
- **Banco SQLite**: adotado por ser leve e portátil, mas estruturado de forma a simular bases analíticas maiores, como se o conjunto de dados tivesse milhões de registros em constante atualização.  
- **Pré-cálculo de métricas**: como `cast_size`, evitando sobrecarga de processamento no Power BI e assegurando escalabilidade.  
- **Criação de `release_date`**: viabilizou análises temporais mais detalhadas, permitindo a evolução de lançamentos por mês e ano.  
- **Modelo estrela**: favorece consultas rápidas e integrações simplificadas com ferramentas de visualização.

### 2.2 Não Técnicas
- **Documentação clara**: optou-se por estruturar README e relatório em formato formal, facilitando a compreensão por diferentes perfis de stakeholders.  
- **Simplicidade das visualizações**: priorizou-se clareza e objetividade, evitando complexidade visual que pudesse prejudicar a interpretação dos resultados.  
- **Enfoque em escalabilidade**: todas as decisões foram tomadas considerando a premissa do desafio de lidar com milhões de registros.

---

## 3. Conclusões da Análise dos Dados

### 3.1 Visão Geral
- **Top países**: Estados Unidos e Índia concentram a maior parte dos títulos disponíveis.  
- **Evolução por lançamentos**: observou-se crescimento relevante a partir da década de 2010, associado à expansão da plataforma Netflix em escala global.  
- **Distribuição de tipos**: a base é composta por **69,62% de filmes** e **30,38% de séries**, evidenciando a predominância do formato cinematográfico.

### 3.2 Análise de Elenco
- **Tamanho do elenco (`cast_size`)**: a média de participantes por título é relativamente baixa, embora haja produções com elencos numerosos, configurando outliers.  
- **Ator mais frequente**: identificado como **Anupam Kher**, presente em maior número de títulos.  
- **Ator mais diversificado**: identificado como **Ron Perlman**, com maior amplitude de atuação em diferentes gêneros.  

### 3.3 Conclusão Geral
O processo demonstrou a capacidade de transformar uma base bruta em um modelo analítico consistente, capaz de suportar análises escaláveis e de fácil integração com ferramentas de BI.  
A ênfase em **escalabilidade e eficiência** assegura que o mesmo pipeline poderia ser aplicado a bases muito maiores, atendendo plenamente à premissa do desafio.  

---
