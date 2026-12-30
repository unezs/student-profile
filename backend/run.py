"""Local development and demo server. Never uses the system Postgres data directory."""
import os
import secrets
import shutil
import subprocess
from pathlib import Path
from dotenv import load_dotenv
import uvicorn

root = Path(__file__).resolve().parent
local = root / ".local"
data = local / "pgdata"


def start_db():
    exe = shutil.which("pg_ctl")
    if not exe:
        candidates = sorted(Path("C:/Program Files/PostgreSQL").glob("*/bin/pg_ctl.exe"))
        if not candidates:
            print("PostgreSQL не найден. Используется SQLite.")
            return None
        exe = str(candidates[-1])
    local.mkdir(exist_ok=True)
    password = local / "password"
    if not (data / "PG_VERSION").exists():
        password.write_text(secrets.token_hex(24), encoding="ascii")
        password.chmod(0o600)
        subprocess.run([str(Path(exe).with_name("initdb")), "-D", data, "-U", "roadmap",
                        "-A", "scram-sha-256", "--pwfile", password, "-E", "UTF8", "--locale=C"], check=True)
    ctl = [exe, "-D", data]
    os.environ["DATABASE_URL"] = ("postgresql+psycopg://roadmap:" + password.read_text(encoding="ascii")
                                  + "@127.0.0.1:55438/postgres")
    if subprocess.run(ctl + ["status"], stdout=subprocess.DEVNULL).returncode:
        subprocess.run(ctl + ["-l", local / "postgres.log", "-o", "-h 127.0.0.1 -p 55438", "-w", "start"], check=True)
        return ctl


if __name__ == "__main__":
    load_dotenv(root / ".env")
    ctl = None if os.getenv("DATABASE_URL") else start_db()
    try:
        uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
    finally:
        if ctl:
            subprocess.run(ctl + ["-m", "fast", "stop"])
