from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, sum as _sum, first, current_timestamp, broadcast, to_json, struct
from pyspark.sql.types import StructType, StructField, StringType, FloatType, IntegerType, BooleanType
import redis
import shutil
import os

# --- CONFIG ---
KAFKA_BOOTSTRAP = "kafka:29092"
TOPIC = "building_energy_stream"
REDIS_HOST = "redis"
MONGO_URI = "mongodb://mongodb:27017/ecotwin.telemetry"
CSV_PATH = "/opt/bitnami/spark/realtime/data/building_dimensions.csv"
# Using /tmp to avoid permission issues in some Docker environments
CHECKPOINT_BASE = "/tmp/spark_checkpoints"

# 1. DEFINE SCHEMAS (Defined globally to be accessible by all functions)
dim_schema = StructType([
    StructField("building_id", StringType(), True),
    StructField("manager_name", StringType(), True),
    StructField("geo_region", StringType(), True),
    StructField("total_sq_ft", IntegerType(), True),
    StructField("construction_year", IntegerType(), True),
    StructField("hvac_model", StringType(), True)
])

# In your PySpark script:

telemetry_schema = StructType([
    # --- Core Metrics ---
    StructField("timestamp_gen", FloatType(), True),
    StructField("building_id", StringType(), True),
    StructField("b_load_kw", FloatType(), True),
    StructField("b_solar_gen_kw", FloatType(), True),
    StructField("b_hvac_power_kw", FloatType(), True),
    StructField("b_lighting_kw", FloatType(), True),
    StructField("b_equipment_kw", FloatType(), True),
    StructField("b_indoor_temp", FloatType(), True),
    StructField("b_occupancy", IntegerType(), True),
    StructField("b_indoor_aqi", IntegerType(), True),
    StructField("b_equip_health", FloatType(), True),
    StructField("b_comfort_index", FloatType(), True),
    StructField("b_energy_efficiency", FloatType(), True),
    StructField("b_cost_rate", FloatType(), True),
    StructField("grid_carbon_intensity", FloatType(), True),
    StructField("b_carbon_rate", FloatType(), True),
    StructField("is_peak_hour", BooleanType(), True),
    StructField("is_day_time", BooleanType(), True),

    # --- Electrical Grid & Power Quality ---
    StructField("elec_power_factor", FloatType(), True),
    StructField("elec_reactive_kvar", FloatType(), True),
    StructField("elec_apparent_kva", FloatType(), True),
    StructField("elec_frequency", FloatType(), True),
    StructField("elec_volt_L1", FloatType(), True),
    StructField("elec_volt_L2", FloatType(), True),
    StructField("elec_volt_L3", FloatType(), True),
    StructField("elec_amp_L1", FloatType(), True),
    StructField("elec_amp_L2", FloatType(), True),
    StructField("elec_amp_L3", FloatType(), True),
    StructField("elec_thd_current", FloatType(), True),
    StructField("elec_thd_voltage", FloatType(), True),
    StructField("elec_ups_battery_pct", FloatType(), True),
    StructField("elec_ups_load_pct", FloatType(), True),

    # --- IEQ (Indoor Environmental Quality) ---
    StructField("ieq_co2_ppm", IntegerType(), True),
    StructField("ieq_voc_ppb", IntegerType(), True),
    StructField("ieq_pm25_indoor", FloatType(), True),
    StructField("ieq_pm10_indoor", FloatType(), True),
    StructField("ieq_noise_db", FloatType(), True),
    StructField("ieq_light_lux", FloatType(), True),
    StructField("ieq_humidity_in", FloatType(), True),
    StructField("ieq_pressure_pa", FloatType(), True),
    StructField("ieq_radon_bqm3", FloatType(), True),
    StructField("ieq_co_ppm", FloatType(), True),
    StructField("ieq_formaldehyde_ppb", FloatType(), True),

    # --- HVAC & Mechanical ---
    StructField("hvac_fan_speed_rpm", IntegerType(), True),
    StructField("hvac_chiller_efficiency_cop", FloatType(), True),
    StructField("water_flow_rate_lpm", FloatType(), True),
    StructField("hvac_filter_health", FloatType(), True),
    StructField("hvac_supply_temp", FloatType(), True),
    StructField("hvac_return_temp", FloatType(), True),
    StructField("boiler_temp_c", FloatType(), True),
    StructField("hvac_outdoor_temp", FloatType(), True),
    StructField("hvac_duct_pressure_pa", FloatType(), True),
    StructField("water_pressure_bar", FloatType(), True),
    StructField("steam_pressure_bar", FloatType(), True),
    StructField("hvac_chiller_vibration", FloatType(), True),
    StructField("water_supply_temp", FloatType(), True),
    StructField("water_return_temp", FloatType(), True),
    StructField("water_consumption_m3", FloatType(), True),

    # --- Renewables & Grid Mix ---
    StructField("pv_generation_kw", FloatType(), True),
    StructField("battery_soc_pct", FloatType(), True),
    StructField("grid_import_kw", FloatType(), True),
    StructField("grid_export_kw", FloatType(), True),
    StructField("pv_efficiency_pct", FloatType(), True),
    StructField("battery_charge_kw", FloatType(), True),
    StructField("wind_turbine_rpm", FloatType(), True),
    StructField("grid_uk_wind_pct", FloatType(), True),
    StructField("grid_uk_solar_pct", FloatType(), True),
    StructField("grid_uk_nuclear_pct", FloatType(), True),

    # --- Network & Security ---
    StructField("net_wifi_devices", IntegerType(), True),
    StructField("net_iot_latency_ms", FloatType(), True),
    StructField("net_bandwidth_mbps", FloatType(), True),
    StructField("net_packet_loss_pct", FloatType(), True),
    StructField("net_server_temp_c", FloatType(), True),
    StructField("net_server_cpu_pct", FloatType(), True),
    StructField("net_server_ram_pct", FloatType(), True),
    StructField("sec_camera_active", IntegerType(), True),
    StructField("sec_door_access_count", IntegerType(), True),
    StructField("sec_intrusion_alerts", IntegerType(), True),
    StructField("sec_badge_swipes", IntegerType(), True),

    # --- Weather & Structure ---
    StructField("weather_outdoor_humidity", FloatType(), True),
    StructField("weather_wind_speed", FloatType(), True),
    StructField("weather_cloud_cover", FloatType(), True),
    StructField("weather_heat_index", FloatType(), True),
    StructField("weather_wind_chill", FloatType(), True),
    StructField("solar_radiation_Wm2", FloatType(), True),
    StructField("struct_vibration_mmps", FloatType(), True),
    StructField("struct_tilt_degrees", FloatType(), True),
    StructField("elevator_trips", IntegerType(), True),

    # --- Safety ---
    StructField("fire_alarm_status", IntegerType(), True),
    StructField("fire_extinguisher_pressure_bar", FloatType(), True),
    StructField("water_leak_sensors", IntegerType(), True),
    StructField("gas_leak_ppm", FloatType(), True),
    StructField("emergency_exit_clear", IntegerType(), True)
])

def clean_checkpoints():
    if os.path.exists(CHECKPOINT_BASE):
        print(f"🧹 Clearing old checkpoints at {CHECKPOINT_BASE}...")
        shutil.rmtree(CHECKPOINT_BASE)
    os.makedirs(CHECKPOINT_BASE, exist_ok=True)

def process_batch(batch_df, batch_id):
    """
    HOT REFRESH LOGIC: This function runs every micro-batch.
    By reading the CSV inside here, we pick up Streamlit changes live.
    """
    if batch_df.count() == 0:
        return

    print(f"⚡ Processing Batch: {batch_id}")

    # 1. Fresh read of Dimension CSV (This is the 'Hot Reload' part)
    try:
        current_dims = spark.read.csv(CSV_PATH, header=True, schema=dim_schema)
    except Exception as e:
        print(f"⚠️ Could not read CSV, using empty dimensions: {e}")
        current_dims = spark.createDataFrame([], dim_schema)

    # 2. Join Streaming data with latest Dimensions
    enriched_batch = batch_df.join(
        broadcast(current_dims), 
        "building_id", 
        "left_outer"
    ).withColumn("event_time", current_timestamp())

    # 3. Save to MongoDB (Append enriched data)
    try:
        enriched_batch.write \
            .format("mongodb") \
            .mode("append") \
            .save()
        print(f"✅ Batch {batch_id} saved to MongoDB.")
    except Exception as e:
        print(f"❌ MongoDB Save Error: {e}")

    # 4. Save to Redis (For Live Dashboard)
    try:
        r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)
        
        # Aggregate Portfolio Stats from this batch
        stats = enriched_batch.select(
            _sum("b_load_kw").alias("total_load"),
            _sum("b_cost_rate").alias("total_cost"),
            _sum("b_carbon_rate").alias("total_carbon")
        ).collect()[0]

        r.set("portfolio_total_load", str(round(stats['total_load'] or 0, 2)))
        r.set("portfolio_total_cost", str(round(stats['total_cost'] or 0, 4)))
        r.set("portfolio_total_carbon", str(round(stats['total_carbon'] or 0, 3)))

        # Send latest snapshots per building (including updated manager info)
        # We take the 'first' record for each building in this batch
        latest_snapshots = enriched_batch.withColumn("json_str", to_json(struct("*"))) \
            .groupBy("building_id").agg(first("json_str").alias("data")) \
            .collect()

        for row in latest_snapshots:
            r.set(f"live:{row['building_id']}", row['data'])

        print(f"✨ Batch {batch_id} pushed to Redis with updated metadata.")
    except Exception as e:
        print(f"⚠️ Redis Push Error: {e}")

def run_job():
    clean_checkpoints()

    # Use a global spark session so the batch function can use it
    global spark
    spark = SparkSession.builder \
        .appName("EcoTwin_HotReload_Engine") \
        .config("spark.mongodb.write.connection.uri", MONGO_URI) \
        .config("spark.jars.packages", "org.mongodb.spark:mongo-spark-connector_2.12:10.2.1") \
        .config("spark.sql.shuffle.partitions", "2") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    # 1. Read Raw Kafka Stream
    raw_stream = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP) \
        .option("subscribe", TOPIC) \
        .option("startingOffsets", "latest") \
        .load()

    # 2. Parse JSON (Fact data only)
    fact_stream = raw_stream.select(
        from_json(col("value").cast("string"), telemetry_schema).alias("data")
    ).select("data.*")

    # 3. Trigger Unified Sink Loop
    # We use foreachBatch to handle both Mongo and Redis in one pass with fresh Joins
    query = fact_stream.writeStream \
        .foreachBatch(process_batch) \
        .option("checkpointLocation", f"{CHECKPOINT_BASE}/unified_v3") \
        .trigger(processingTime="5 seconds") \
        .start()

    print("🚀 HOT REFRESH ENGINE ONLINE")
    print("Changes made in Streamlit Building Manager will reflect live in 5-10 seconds.")
    query.awaitTermination()

if __name__ == "__main__":
    run_job()