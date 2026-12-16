
# ==========================================
# HOMEKART - PYSPARK SALES ANALYTICS
# ==========================================

import os
import sys
import csv

from pathlib import Path
from decimal import Decimal

from db_connection import get_connection

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


# ==========================================
# OUTPUT DIRECTORY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# MYSQL DATA EXTRACTION
# ==========================================

def extract_data(query, filename):

    connection = get_connection()

    cursor = connection.cursor()

    try:

        cursor.execute(query)

        columns = [
            item[0]
            for item in cursor.description
        ]

        rows = cursor.fetchall()

        file_path = OUTPUT_DIR / filename

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow(columns)

            writer.writerows(rows)

        print(
            f"Extracted {len(rows)} records: "
            f"{filename}"
        )

        return file_path

    finally:

        cursor.close()

        connection.close()


# ==========================================
# EXPORT ANALYTICS RESULTS
# ==========================================

def export_report(df, filename):

    file_path = OUTPUT_DIR / filename

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(df.columns)

        for row in df.toLocalIterator():

            writer.writerow(list(row))

    print(f"Report saved: {filename}")


# ==========================================
# MAIN ANALYTICS APPLICATION
# ==========================================

def main():

    print("\n================================")
    print("HOMEKART SALES ANALYTICS")
    print("================================")


    # ======================================
    # EXTRACT ORDERS
    # ======================================

    orders_file = extract_data(

        """
        SELECT
            order_id,
            user_id,
            total_amount,
            order_status,
            payment_method,
            payment_status,
            order_date
        FROM orders
        """,

        "source_orders.csv"

    )


    # ======================================
    # EXTRACT ORDER ITEMS
    # ======================================

    items_file = extract_data(

        """
        SELECT
            oi.order_id,
            oi.product_id,
            oi.quantity,
            oi.unit_price,
            COALESCE(
                oi.discount_amount, 0
            ) AS discount_amount,
            p.product_name,
            b.business_id,
            b.brand_name,
            c.category_name

        FROM order_items oi

        JOIN products p
            ON oi.product_id = p.product_id

        JOIN businesses b
            ON p.business_id = b.business_id

        JOIN subcategories s
            ON p.subcategory_id =
               s.subcategory_id

        JOIN categories c
            ON s.category_id =
               c.category_id
        """,

        "source_order_items.csv"

    )


    # ======================================
    # EXTRACT INVENTORY
    # ======================================

    inventory_file = extract_data(

        """
        SELECT
            p.product_id,
            p.product_name,
            p.price,
            p.stock_quantity,
            b.brand_name,
            c.category_name

        FROM products p

        JOIN businesses b
            ON p.business_id = b.business_id

        JOIN subcategories s
            ON p.subcategory_id =
               s.subcategory_id

        JOIN categories c
            ON s.category_id =
               c.category_id

        WHERE p.is_available = 1
          AND b.is_active = 1
        """,

        "source_inventory.csv"

    )


    # ======================================
    # CREATE SPARK SESSION
    # ======================================

    spark = (

        SparkSession.builder

        .appName("HomeKart Sales Analytics")

        .master("local[1]")

        .config(
            "spark.ui.enabled",
            "false"
        )

        .config(
            "spark.driver.host",
            "127.0.0.1"
        )

        .config(
            "spark.driver.bindAddress",
            "127.0.0.1"
        )

        .config(
            "spark.sql.shuffle.partitions",
            "2"
        )

        .getOrCreate()

    )

    spark.sparkContext.setLogLevel("ERROR")

    try:

        print(
            "\nSpark Version:",
            spark.version
        )


        # ==================================
        # READ MYSQL EXTRACTS INTO PYSPARK
        # ==================================

        orders = spark.read.csv(

            str(orders_file),

            header=True,

            schema="""
                order_id LONG,
                user_id LONG,
                total_amount DECIMAL(14,2),
                order_status STRING,
                payment_method STRING,
                payment_status STRING,
                order_date TIMESTAMP
            """

        )

        items = spark.read.csv(

            str(items_file),

            header=True,

            schema="""
                order_id LONG,
                product_id LONG,
                quantity INT,
                unit_price DECIMAL(14,2),
                discount_amount DECIMAL(14,2),
                product_name STRING,
                business_id LONG,
                brand_name STRING,
                category_name STRING
            """

        )

        inventory = spark.read.csv(

            str(inventory_file),

            header=True,

            schema="""
                product_id LONG,
                product_name STRING,
                price DECIMAL(14,2),
                stock_quantity INT,
                brand_name STRING,
                category_name STRING
            """

        )


        # ==================================
        # FILTER VALID AND PAID ORDERS
        # ==================================

        valid_orders = orders.filter(

            F.lower(
                F.col("order_status")
            ) != "cancelled"

        )

        paid_orders = valid_orders.filter(

            F.lower(
                F.col("payment_status")
            ) == "paid"

        )


        # ==================================
        # JOIN ORDERS AND PRODUCTS
        # ==================================

        sales = items.join(

            paid_orders.select(
                "order_id",
                "user_id",
                "order_date"
            ),

            on="order_id",

            how="inner"

        )

        sales = sales.withColumn(

            "revenue",

            (
                F.col("quantity")
                * F.col("unit_price")
                - F.col("discount_amount")
            ).cast("decimal(16,2)")

        )


        # ==================================
        # 1. OVERALL SALES SUMMARY
        # ==================================

        summary = orders.agg(

            F.countDistinct(
                "order_id"
            ).alias("total_orders"),

            F.countDistinct(

                F.when(

                    (
                        F.lower(
                            F.col("payment_status")
                        ) == "paid"
                    )
                    &
                    (
                        F.lower(
                            F.col("order_status")
                        ) != "cancelled"
                    ),

                    F.col("order_id")

                )

            ).alias("paid_orders"),

            F.coalesce(

                F.sum(

                    F.when(

                        (
                            F.lower(
                                F.col("payment_status")
                            ) == "paid"
                        )
                        &
                        (
                            F.lower(
                                F.col("order_status")
                            ) != "cancelled"
                        ),

                        F.col("total_amount")

                    ).otherwise(0)

                ),

                F.lit(0)

            ).alias("paid_revenue")

        )

        print("\nOVERALL SALES SUMMARY")

        summary.show(truncate=False)

        export_report(
            summary,
            "sales_summary.csv"
        )


        # ==================================
        # 2. TOP SELLING PRODUCTS
        # ==================================

        top_products = sales.groupBy(

            "product_id",

            "product_name"

        ).agg(

            F.sum(
                "quantity"
            ).alias("units_sold"),

            F.sum(
                "revenue"
            ).alias("total_revenue")

        ).orderBy(

            F.desc("units_sold")

        )

        print("\nTOP SELLING PRODUCTS")

        top_products.show(10, truncate=False)

        export_report(
            top_products,
            "top_products.csv"
        )


        # ==================================
        # 3. CATEGORY PERFORMANCE
        # ==================================

        category_sales = sales.groupBy(

            "category_name"

        ).agg(

            F.sum(
                "quantity"
            ).alias("units_sold"),

            F.sum(
                "revenue"
            ).alias("total_revenue")

        ).orderBy(

            F.desc("total_revenue")

        )

        print("\nCATEGORY PERFORMANCE")

        category_sales.show(truncate=False)

        export_report(
            category_sales,
            "category_sales.csv"
        )


        # ==================================
        # 4. SELLER PERFORMANCE
        # ==================================

        seller_sales = sales.groupBy(

            "business_id",

            "brand_name"

        ).agg(

            F.countDistinct(
                "order_id"
            ).alias("total_orders"),

            F.sum(
                "quantity"
            ).alias("units_sold"),

            F.sum(
                "revenue"
            ).alias("total_revenue")

        ).orderBy(

            F.desc("total_revenue")

        )

        print("\nSELLER PERFORMANCE")

        seller_sales.show(truncate=False)

        export_report(
            seller_sales,
            "seller_performance.csv"
        )


        # ==================================
        # 5. MONTHLY REVENUE
        # ==================================

        monthly_sales = paid_orders.withColumn(

            "month",

            F.date_format(
                "order_date",
                "yyyy-MM"
            )

        ).groupBy(

            "month"

        ).agg(

            F.countDistinct(
                "order_id"
            ).alias("total_orders"),

            F.sum(
                "total_amount"
            ).alias("total_revenue")

        ).orderBy("month")

        print("\nMONTHLY REVENUE")

        monthly_sales.show(truncate=False)

        export_report(
            monthly_sales,
            "monthly_sales.csv"
        )


        # ==================================
        # 6. CUSTOMER PURCHASE ANALYTICS
        # ==================================

        customer_sales = paid_orders.groupBy(

            "user_id"

        ).agg(

            F.countDistinct(
                "order_id"
            ).alias("total_orders"),

            F.sum(
                "total_amount"
            ).alias("total_spending")

        ).orderBy(

            F.desc("total_spending")

        )

        print("\nCUSTOMER PURCHASE ANALYTICS")

        customer_sales.show(truncate=False)

        export_report(
            customer_sales,
            "customer_analytics.csv"
        )


        # ==================================
        # 7. LOW STOCK PRODUCTS
        # ==================================

        low_stock = inventory.filter(

            F.col("stock_quantity") <= 10

        ).orderBy("stock_quantity")

        print("\nLOW STOCK PRODUCTS")

        low_stock.show(truncate=False)

        export_report(
            low_stock,
            "low_stock_products.csv"
        )


        # ==================================
        # 8. PAYMENT METHOD ANALYTICS
        # ==================================

        payment_analysis = orders.groupBy(

            "payment_method",

            "payment_status"

        ).agg(

            F.countDistinct(
                "order_id"
            ).alias("total_orders"),

            F.sum(
                "total_amount"
            ).alias("order_value")

        )

        print("\nPAYMENT METHOD ANALYTICS")

        payment_analysis.show(truncate=False)

        export_report(
            payment_analysis,
            "payment_analytics.csv"
        )


        # ==================================
        # 9. DISCOUNT ANALYTICS
        # ==================================

        discount_analysis = sales.groupBy(

            "category_name"

        ).agg(

            F.sum(
                "discount_amount"
            ).alias("total_discount"),

            F.sum(
                "revenue"
            ).alias("net_revenue")

        )

        print("\nDISCOUNT ANALYTICS")

        discount_analysis.show(truncate=False)

        export_report(
            discount_analysis,
            "discount_analytics.csv"
        )


        print("\n================================")
        print("HOMEKART ANALYTICS COMPLETED")
        print("================================")

        print(
            "Reports saved in:",
            OUTPUT_DIR
        )

    finally:

        spark.stop()


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    main()
