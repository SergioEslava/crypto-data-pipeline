# Crypto Data Pipeline

Pipeline de datos para capturar precios públicos de criptomonedas desde CoinGecko, procesarlos en AWS y servirlos para analítica con Athena y Superset.

## Arquitectura

1. `ingest_data`: consulta CoinGecko y guarda el payload crudo en S3.
2. `process_data`: normaliza los datos con Pandas y genera un dataset Parquet limpio.
3. `build_curated`: construye una capa analítica agregada por día y moneda.
4. `refresh_athena_metadata`: ejecuta `MSCK REPAIR TABLE` para que Athena descubra nuevas particiones.

```text
s3://crypto-data/
├── raw/crypto_prices/date=YYYY-MM-DD/hour=HH/data.json
├── processed/crypto_prices/date=YYYY-MM-DD/hour=HH/data.parquet
└── curated/crypto_prices/date=YYYY-MM-DD/data.parquet
```

## Estructura del repo

```text
configs/   Configuración y ejemplos de despliegue
dags/      DAG de Airflow
src/       Lógica del pipeline
tests/     Tests unitarios
```

## Variables de entorno

```bash
AWS_REGION=eu-west-1
S3_BUCKET=crypto-data
TRACKED_COINS=bitcoin,ethereum,solana
VS_CURRENCY=usd
ATHENA_DATABASE=crypto_analytics
ATHENA_TABLE=crypto_prices_curated
ATHENA_OUTPUT_S3=s3://crypto-data/athena-results/
ATHENA_WORKGROUP=primary
```

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución en Airflow

1. Copia el DAG `dags/crypto_prices_pipeline.py` en tu instancia de Airflow.
2. Asegura que Airflow puede importar el paquete `src.crypto_data_pipeline`.
3. Configura credenciales AWS con permisos sobre S3 y Athena.
4. Crea en Athena una tabla externa apuntando a `s3://crypto-data/curated/crypto_prices/`.

Ejemplo de definición para Athena:

```sql
CREATE EXTERNAL TABLE IF NOT EXISTS crypto_analytics.crypto_prices_curated (
  coin string,
  avg_price_usd double,
  min_price_usd double,
  max_price_usd double,
  observations bigint,
  sma_3 double
)
PARTITIONED BY (`date` string)
STORED AS PARQUET
LOCATION 's3://crypto-data/curated/crypto_prices/';
```

## Visualización en Superset

Conecta Superset a Athena y construye un dashboard con:

- Evolución temporal de `avg_price_usd`
- Comparativa BTC vs ETH
- Media móvil simple `sma_3`
- Máximos y mínimos diarios

## Tests

```bash
pytest
```
