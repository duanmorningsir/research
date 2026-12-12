"""Run the hosted pilot with the dedicated PostgreSQL login."""

import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import parse_qsl, unquote, urlsplit


WRITER = "research_gold_pilot_writer"


def connection_env(database_url, project_ref):
    try:
        url = urlsplit(database_url)
        port = url.port
        password = unquote(url.password or "", errors="strict")
        options = dict(parse_qsl(url.query, strict_parsing=True))
    except ValueError:
        raise SystemExit("Invalid Supabase pilot database URL.") from None

    if not re.fullmatch(r"[a-z0-9]{20}", project_ref):
        raise SystemExit("Configure the isolated Supabase project reference.")

    host = url.hostname or ""
    direct = host == f"db.{project_ref}.supabase.co" and url.username == WRITER
    pooler = re.fullmatch(r"[a-z0-9-]+\.pooler\.supabase\.com", host) and url.username == f"{WRITER}.{project_ref}"
    if (
        url.scheme not in ("postgres", "postgresql") or not (direct or pooler)
        or url.path != "/postgres" or port not in (None, 5432) or url.fragment
        or set(options) - {"sslmode", "sslrootcert"} or not password
        or any(char in password for char in "\x00\r\n")
    ):
        raise SystemExit("Use the isolated project's dedicated writer and direct or session connection.")

    return {
        "PGHOST": host,
        "PGPORT": "5432",
        "PGDATABASE": "postgres",
        "PGUSER": url.username,
        "PGPASSWORD": password,
        "PGCONNECT_TIMEOUT": "15",
        "PGGSSENCMODE": "disable",
        "PGSSLMODE": "verify-full",
        "PGSSLROOTCERT": "/etc/ssl/certs/ca-certificates.crt",
    }


def main():
    phase = os.environ.get("PILOT_PHASE")
    if phase not in ("initial", "replay"):
        raise SystemExit("Select the initial or replay pilot phase.")

    env = {name: value for name, value in os.environ.items() if not name.startswith(("PILOT_", "PG"))}
    env.update(connection_env(os.environ.get("PILOT_DATABASE_URL", ""), os.environ.get("PILOT_PROJECT_REF", "")))
    sql = Path(__file__).with_name(f"pilot_{phase}.sql")
    with tempfile.TemporaryDirectory() as directory:
        if certificate := os.environ.get("PILOT_CA_CERT"):
            ca_path = Path(directory) / "ca.pem"
            ca_path.write_text(certificate, encoding="utf-8")
            env["PGSSLROOTCERT"] = str(ca_path)
        result = subprocess.run(["psql", "-X", "-w", "--set=ON_ERROR_STOP=1", "-f", str(sql)], env=env)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
