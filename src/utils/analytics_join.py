# 1. Lendo as duas tabelas limpas da camada Processed
caminho_fin = "s3a://data-lake/processed/fiis_metricas_financeiras.parquet"
caminho_geo = "s3a://data-lake/processed/galpoes_distancias.parquet"

df_financeiro = spark.read.parquet(caminho_fin)
df_espacial = spark.read.parquet(caminho_geo)

# 2. Transformando os DataFrames em "Tabelas Temporárias" (Views)
# Isso permite que a gente escreva queries SQL normais em cima dos arquivos Parquet
df_financeiro.createOrReplaceTempView("tb_financeiro")
df_espacial.createOrReplaceTempView("tb_espacial")

# 3. A Query Analítica de Negócio (Usando CTE - Common Table Expressions)
query_analitica = """
    WITH DistanciaMedia_Galpoes AS (
        -- Passo A: Calcula a distância média do portfólio de cada FII até o Porto
        SELECT 
            fii,
            ROUND(AVG(distancia_porto_santos_km), 2) AS dist_media_porto_km
        FROM tb_espacial
        GROUP BY fii
    )
    -- Passo B: Faz o JOIN com a volatilidade e ordena do mais próximo ao mais distante
    SELECT 
        f.fii,
        d.dist_media_porto_km,
        f.volatilidade_diaria_pct,
        f.preco_medio_historico
    FROM tb_financeiro f
    INNER JOIN DistanciaMedia_Galpoes d ON f.fii = d.fii
    ORDER BY d.dist_media_porto_km ASC
"""

print("Executando o motor de processamento distribuído do Spark SQL...\n")
df_resultado_final = spark.sql(query_analitica)

# 4. Exibindo o grande resultado do MVP
print("=== INSIGHT FINAL: CORRELAÇÃO RISCO x LOCALIZAÇÃO ===")
df_resultado_final.show()

# 5. (Opcional) Salvando o dataset analítico final para o time de BI (PowerBI/Metabase) plugar
df_resultado_final.write.mode("overwrite").parquet("s3a://data-lake/processed/insight_volatilidade_distancia.parquet")