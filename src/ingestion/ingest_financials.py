import yfinance as yf
import pandas as pd

# 1. Configuração do S3 Mock (MinIO)
# É assim que enganamos o Pandas para ele achar que está falando com a AWS
storage_options = {
    "key": "minioadmin",
    "secret": "minioadmin",
    "client_kwargs": {
        "endpoint_url": "http://minio:9000", # Nome do serviço dentro da rede do Docker
        "region_name": "us-east-1"
    }
}

# 2. Definindo nossa carteira MVP de FIIs de Logística
# O ".SA" no final indica ao Yahoo Finance que é um ativo da B3 (bolsa brasileira)
tickers_fiis = ["BTLG11.SA", "XPLG11.SA", "HGLG11.SA", "VILG11.SA"]

def extrair_dados_fii(ticker):
    print(f"Extraindo dados de: {ticker}...")
    fundo = yf.Ticker(ticker)
    
    # Baixa o histórico dos últimos 2 anos
    df = fundo.history(period="2y")
    
    # 3. Boas práticas de Engenharia de Dados:
    # Transformar o índice (Data) em coluna e padronizar nomes
    df.reset_index(inplace=True)
    df.columns = [col.lower().replace(" ", "_") for col in df.columns]
    
    # Adicionar uma coluna com o nome do fundo para sabermos de quem é o dado
    df['fii'] = ticker.replace(".SA", "")
    
    return df

# 4. Executando a extração para todos os fundos
lista_dataframes = []
for ticker in tickers_fiis:
    df_temp = extrair_dados_fii(ticker)
    lista_dataframes.append(df_temp)

# Empilha todos os dataframes em um só
df_raw = pd.concat(lista_dataframes, ignore_index=True)

# Correção técnica: O formato Parquet às vezes briga com fusos horários (timezones).
# Removemos a informação de fuso horário da coluna 'date' para evitar erros na hora de salvar.
df_raw['date'] = df_raw['date'].dt.tz_localize(None)

# 5. Salvando no nosso Data Lake (MinIO)
caminho_s3 = "s3://data-lake/raw/cotacoes_fiis_logistica.parquet"

print(f"\nSalvando dados em {caminho_s3}...")

df_raw.to_parquet(
    caminho_s3, 
    index=False, 
    storage_options=storage_options,
    engine='pyarrow'
)

print("Ingestão concluída com sucesso! 🚀")
# Mostra as primeiras linhas só para conferirmos
display(df_raw.head())