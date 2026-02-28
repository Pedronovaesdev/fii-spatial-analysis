import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

# Mock dos Modais Logísticos (Portos e Aeroportos)
dados_modais = [
    {"nome_modal": "Porto de Santos", "tipo": "Porto", "lat": -23.9722, "lon": -46.2936},
    {"nome_modal": "Aeroporto de Guarulhos", "tipo": "Aeroporto", "lat": -23.4356, "lon": -46.4731}
]
df_modais = pd.DataFrame(dados_modais)

gdf_modais = gpd.GeoDataFrame(
    df_modais, 
    geometry=gpd.points_from_xy(df_modais.lon, df_modais.lat),
    crs="EPSG:4326" # EPSG:4326 é o padrão mundial do GPS (Lat/Lon em graus)
)

dados_galpoes = [
    {"fii": "BTLG11", "galpao": "BTLG Cajamar", "lat": -23.3276, "lon": -46.8528},
    {"fii": "HGLG11", "galpao": "HGLG Louveira", "lat": -23.0844, "lon": -46.9486},
    {"fii": "VILG11", "galpao": "VILG Extrema", "lat": -22.8550, "lon": -46.3150},
    {"fii": "XPLG11", "galpao": "XPLG Barueri", "lat": -23.5113, "lon": -46.8728}
]
df_galpoes = pd.DataFrame(dados_galpoes)
gdf_galpoes = gpd.GeoDataFrame(
    df_galpoes, 
    geometry=gpd.points_from_xy(df_galpoes.lon, df_galpoes.lat),
    crs="EPSG:4326"
)

print("Sistemas de coordenadas definidos. Preparando cálculos...")

gdf_modais_metros = gdf_modais.to_crs("EPSG:31983")
gdf_galpoes_metros = gdf_galpoes.to_crs("EPSG:31983")


porto_santos = gdf_modais_metros[gdf_modais_metros['nome_modal'] == 'Porto de Santos'].geometry.iloc[0]

# O GeoPandas calcula a distância euclidiana diretamente no mapa projetado em metros
gdf_galpoes_metros['distancia_porto_santos_km'] = gdf_galpoes_metros.geometry.distance(porto_santos) / 1000

# Volta para o Pandas normal para podermos salvar no S3 (formato tabular)
df_final_espacial = pd.DataFrame(gdf_galpoes_metros.drop(columns='geometry'))

print("\nDistâncias Calculadas (em KM):")
display(df_final_espacial)

# 5. Salvando na camada Processed no MinIO
storage_options = {
    "key": "minioadmin",
    "secret": "minioadmin",
    "client_kwargs": {"endpoint_url": "http://minio:9000", "region_name": "us-east-1"}
}

caminho_espacial = "s3://data-lake/processed/galpoes_distancias.parquet"
df_final_espacial.to_parquet(caminho_espacial, index=False, storage_options=storage_options, engine='pyarrow')
print(f"\nDados espaciais salvos em {caminho_espacial}")