import pytest
from databricks.connect import DatabricksSession
from pyspark.sql import functions as F

def test_databricks_spark_session():
    
    spark = DatabricksSession.builder.profile(profile='dev').getOrCreate()
    data = spark.sql("SELECT 1")
    assert '1' in data.columns
    assert max(data.select(F.col('1')).collect()[0])==1
        
        