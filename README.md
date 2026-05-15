# 🏗️ FII Spatial Analysis: Data Lakehouse & Geo-Financial Analytics

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Apache Spark](https://img.shields.io/badge/Apache%20Spark-PySpark-orange.svg)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)
![MinIO](https://img.shields.io/badge/MinIO-S3_Compatible-C7202C.svg)
![GeoPandas](https://img.shields.io/badge/GeoPandas-Spatial_Analysis-139C5A.svg)

## 📌 Visão Geral do Projeto
Este projeto implementa um pipeline de dados analítico (ETL/ELT) de ponta a ponta para responder a uma hipótese complexa de negócios no mercado financeiro: **"A proximidade física dos galpões de Fundos de Investimento Imobiliário (FIIs) logísticos a grandes modais de transporte (portos, aeroportos) reduz a volatilidade financeira do ativo na bolsa?"**

Para responder a isso, construímos uma arquitetura de **Data Lakehouse local**, ingerindo dados financeiros reais e dados geoespaciais, processando-os de forma distribuída e cruzando informações de mercado com distâncias físicas reais.

## 🏛️ Arquitetura de Dados

O projeto utiliza o padrão de camadas de um Data Lake (Raw e Processed), orquestrado em um ambiente conteinerizado.

```mermaid

graph TD
    subgraph Ingestao ["Ingestão (Extract)"]
        API_YF[yfinance API] -->|Série Histórica| RAW_FIN[(Camada Raw: S3/MinIO)]
        GEO_DATA[GeoPandas/Scraping] -->|Coordenadas| RAW_GEO[(Camada Raw: S3/MinIO)]
    end

    subgraph Processamento ["Processamento (Transform)"]
        RAW_FIN --> SPARK_JOB[PySpark: Cálculo de Volatilidade]
        RAW_GEO --> GEO_JOB[GeoPandas: Projeção UTM e Distância Métrica]
    end

    subgraph Analytics ["Analytics (Load & Serve)"]
        SPARK_JOB -->|Parquet| PROC_FIN[(Camada Processed: S3/MinIO)]
        GEO_JOB -->|Parquet| PROC_GEO[(Camada Processed: S3/MinIO)]
        PROC_FIN --> SPARK_SQL[Spark SQL: JOIN Espacial-Financeiro]
        PROC_GEO --> SPARK_SQL
        SPARK_SQL --> INSIGHT([Dataset Analítico Final])
    end
```

## Stack Tecnológica

- Linguagem Principal: Python

- Processamento Distribuído & SQL: Apache Spark (PySpark), Spark SQL

- Engenharia Geoespacial: GeoPandas, Shapely (Conversão de CRS GPS EPSG:4326 para UTM EPSG:31983)

- Ingestão de Dados: yfinance (APIs Financeiras)

- Storage / Data Lake: MinIO (Object Storage 100% compatível com a API do AWS S3)

- Formatos de Arquivo: Apache Parquet (Colunar, tipado e com compressão Snappy)

- Infraestrutura: Docker & Docker Compose

##  📂 Estrutura do Repositório

```Plaintext
fii-spatial-analysis/
├── data/                    # Ignorado no git (volume local do MinIO e testes)
├── notebooks/               # Jupyter Notebooks para exploração (Jupyter Lab no Docker)
├── src/                     # Código fonte de produção
│   ├── ingestion/           # Scripts de extração (APIs, Geo)
│   ├── processing/          # Jobs PySpark (Engenharia de features financeiras)
│   ├── spatial/             # Scripts de cálculo de distâncias
│   └── utils/               # Conexões S3 (boto3) e helpers
├── docker-compose.yml       # Orquestração da infra (MinIO + Jupyter/Spark)
├── requirements.txt         # Dependências Python
└── README.md                # Documentação

```

## Como Executar o Projeto Localmente
1. Clone o repositório:

```Bash
git clone [https://github.com/SEU_USUARIO/fii-spatial-analysis.git](https://github.com/SEU_USUARIO/fii-spatial-analysis.git)
cd fii-spatial-analysis
```

2. Suba a infraestrutura via Docker:

``` Bash
docker-compose up -d
Isso iniciará o Data Lake (MinIO) na porta 9000/9001 e o ambiente PySpark (Jupyter) na porta 8888.
```

3. Configure o Storage:

Acesse http://localhost:9001 (User/Pass: minioadmin).

Crie um bucket chamado data-lake.

4. Execute o Pipeline:

Acesse o Jupyter Lab checando os logs do container (docker logs fii_pyspark_env para pegar o token).

Execute os scripts na ordem: Ingestão Financeira -> Processamento Espacial -> Spark SQL Analytics.
