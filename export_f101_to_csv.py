from __future__ import annotations

import argparse
import logging
from pathlib import Path

import psycopg2

from p14_env import load_p14_dotenv, postgres_connect_kwargs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("export_f101")

_F101_COLUMNS = (
    "from_date",
    "to_date",
    "chapter",
    "ledger_account",
    "characteristic",
    "balance_in_rub",
    "balance_in_val",
    "balance_in_total",
    "turn_deb_rub",
    "turn_deb_val",
    "turn_deb_total",
    "turn_cre_rub",
    "turn_cre_val",
    "turn_cre_total",
    "balance_out_rub",
    "balance_out_val",
    "balance_out_total",
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export DM.DM_F101_ROUND_F to CSV")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("out") / "dm_f101_round_f.csv",
        help="Путь к CSV (по умолчанию out/dm_f101_round_f.csv относительно Project_1_4)",
    )
    args = parser.parse_args()

    used_env = load_p14_dotenv()
    if used_env is None:
        log.warning(
            "Файл .env не найден ни в Project_1_4, ни в Project_1.1 — используются значения по умолчанию / os.environ"
        )
    else:
        log.info("Загружены переменные из %s", used_env)

    out_path = args.output
    if not out_path.is_absolute():
        out_path = (Path(__file__).resolve().parent / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cols_sql = ", ".join(f'"{c}"' for c in _F101_COLUMNS)
    copy_sql = f"""
COPY (
    SELECT {cols_sql}
    FROM "DM"."DM_F101_ROUND_F"
) TO STDOUT WITH (FORMAT csv, HEADER true, DELIMITER ';', ENCODING 'UTF8')
"""

    kwargs = postgres_connect_kwargs()
    log.info(
        "Подключение к PostgreSQL: host=%s port=%s db=%s user=%s",
        kwargs["host"],
        kwargs["port"],
        kwargs["dbname"],
        kwargs["user"],
    )

    conn = psycopg2.connect(**kwargs)
    try:
        with conn.cursor() as cur, open(
            out_path, "w", encoding="utf-8", newline=""
        ) as f:
            log.info("Выгрузка COPY → %s", out_path)
            cur.copy_expert(copy_sql, f)
        log.info("Готово: файл записан (%s байт)", out_path.stat().st_size)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
