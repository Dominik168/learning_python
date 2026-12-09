class CSVLoader(BaseLoader):

    def __init__(self, spark, config):
        self.spark = spark
        self.config = config

    def load_source_data(self) -> "DataFrame":
        from pyspark.sql import functions as F
        from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType

        schema = StructType([
                StructField("transaction_id", IntegerType(), nullable=False),
                StructField("sale_time", StringType(), nullable=False),
                StructField("amount", DoubleType(), nullable=True),
                StructField("product", StringType(), nullable=False),
            ])

        df = self.spark.read.csv(self.config.path, header=True, schema=schema)
        df = df.withColumn("sale_time", F.to_timestamp("sale_time"))
        total = df.count()
        valid_df = df.filter(F.col("amount").isNotNull())
        dropped = total - valid_df.count()
        if dropped > 0:
            logger.warning(f"Dropped {dropped} rows from source {self.config.path}")
        return valid_df
