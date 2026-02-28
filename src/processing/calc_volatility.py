from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lag, stddev, mean, round
from pyspark.sql.window import Window

print("Iniciando a Spark Session e baixando os conectores do S3...")
print("(Isso pode levar alguns instantes na primeira execução)")

spark = SparkSession.builder \
    .appName("Processamento_FIIs_Logistica") \
    .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.2,com.amazonaws:aws-java-sdk-bundle:1.11.1026") \
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
    .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
    .config("spark.hadoop.fs.s3a.secret.key", "minioadmin") \
    .config("spark.hadoop.fs.s3a.path.style.access", "true") \
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
    .getOrCreate()


caminho_raw = "s3a://data-lake/raw/cotacoes_fiis_logistica.parquet"
df_raw = spark.read.parquet(caminho_raw)

# Engenharia de Features: Calculando o Retorno Diário
window_spec = Window.partitionBy("fii").orderBy("date")

# Fórmula do retorno: (Preço Atual - Preço Anterior) / Preço Anterior
df_retornos = df_raw.withColumn("preco_anterior", lag("close", 1).over(window_spec)) \
    .withColumn("retorno_diario", (col("close") - col("preco_anterior")) / col("preco_anterior"))

# Agregação: Calculando a Volatilidade Histórica (Desvio Padrão)
df_metricas = df_retornos.groupBy("fii").agg(
    round(stddev("retorno_diario") * 100, 4).alias("volatilidade_diaria_pct"),
    round(mean("close"), 2).alias("preco_medio_historico")
)

print("\nMétricas calculadas com sucesso! Visualização do Dataframe Spark:")
df_metricas.show()

# Salvando o resultado na camada Processed
caminho_processed = "s3a://data-lake/processed/fiis_metricas_financeiras.parquet"

print(f"\nSalvando dados processados em {caminho_processed}...")


df_metricas.write.mode("overwrite").parquet(caminho_processed)

print("Processamento PySpark concluído")