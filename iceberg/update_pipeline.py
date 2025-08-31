# update_pipeline.py
from datetime import datetime
import schedule
import time
import subprocess

def update_iceberg():
    subprocess.run(["uv", "run", "python", "iceberg_writer.py"])
    print(f"Updated at {datetime.now()}")

schedule.every().hour.do(update_iceberg)

if __name__ == "__main__":
    update_iceberg()  # Run once immediately
    while True:
        schedule.run_pending()
        time.sleep(60)