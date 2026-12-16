
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"
os.environ["PYTHONFAULTHANDLER"] = "1"

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum

spark = (
    SparkSession.builder
    .appName("HomeKart Spark Test")
    .master("local[1]")
    .config("spark.ui.enabled", "false")
    .config("spark.driver.host", "127.0.0.1")
    .config("spark.driver.bindAddress", "127.0.0.1")
    .config("spark.python.worker.reuse", "false")
    .config("spark.sql.shuffle.partitions", "1")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:

    print("\nSpark Version:", spark.version)
    print("Python Path:", sys.executable)

    print("\nTEST 1: SPARK SESSION")

    spark.range(5).show()

    print("\nTEST 1 SUCCESSFUL")

    print("\nTEST 2: PYTHON WORKER")

    data = [
        ("Mango Pickle", 250, 2),
        ("Chocolate", 300, 3),
        ("Clay Art", 500, 1),
        ("Flowers", 350, 2),
        ("Jewellery", 450, 2)
    ]

    df = spark.createDataFrame(
        data,
        ["product", "price", "quantity"]
    )

    df = df.withColumn(
        "revenue",
        col("price") * col("quantity")
    )

    df.show()

    df.agg(
        sum("revenue").alias("total_revenue")
    ).show()

    print("\nPYSPARK TEST SUCCESSFUL")

finally:

    spark.stop()
