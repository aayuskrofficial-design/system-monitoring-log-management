from flask import Flask, render_template
import psutil
import time
import logging
import sqlite3

app = Flask(__name__)

logging.basicConfig(
    filename="system_monitor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("System Monitoring Tool started")


def init_db():
    conn = sqlite3.connect("monitor.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS system_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpu REAL,
            ram REAL,
            disk REAL,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_reading(cpu, ram, disk):
    conn = sqlite3.connect("monitor.db")

    conn.execute("""
        INSERT INTO system_history (cpu, ram, disk, timestamp)
        VALUES (?, ?, ?, datetime('now', 'localtime'))
    """, (cpu, ram, disk))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect("monitor.db")

    record = conn.execute(
        "SELECT * FROM system_history ORDER BY id DESC LIMIT 10"
    ).fetchall()

    conn.close()
    return record


def get_logs():
    try:
        with open("system_monitor.log", "r") as file:
            logs = file.readlines()

        return logs[-10:][::-1]

    except FileNotFoundError:
        return []


def get_health_status(cpu, ram, disk):

    highest = max(cpu, ram, disk)

    if highest >= 90:
        return "Critical"

    elif highest >= 70:
        return "Warning"

    else:
        return "Healthy"


@app.route('/')
def home():

    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage("C:\\").percent

    save_reading(cpu, ram, disk)

    logging.info(
        f"CPU: {cpu}% | RAM: {ram}% | Disk: {disk}%"
    )

    uptime = time.time() - psutil.boot_time()

    hour = int(uptime // 3600)
    minutes = int((uptime % 3600) // 60)

    # Calculate system health
    health_status = get_health_status(cpu, ram, disk)

    # Generate health alerts
    if health_status == "Critical":
        logging.warning(
            "CRITICAL ALERT: System resource usage is very high!"
        )

    elif health_status == "Warning":
        logging.warning(
            "WARNING: System resource usage is high!"
        )

    else:
        logging.info("System health is normal.")

    history = get_history()
    logs = get_logs()

    return render_template(
        "index.html",
        cpu=cpu,
        ram=ram,
        disk=disk,
        hour=hour,
        minutes=minutes,
        history=history,
        logs=logs,
        health_status=health_status
    )


if __name__ == '__main__':
    init_db()
    app.run(debug=True)