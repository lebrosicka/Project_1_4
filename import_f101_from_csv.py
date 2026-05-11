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
log = logging.getLogger("import_f101")

# По умолчанию тот же путь, что у export_f101_to_csv.py (-o out/dm_f101_round_f.csv).
_DEFAULT_INPUT_CSV = Path("out") / "dm_f101_round_f.csv"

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
    parser = argparse.ArgumentParser(
        description="Import CSV into DM.DM_F101_ROUND_F_V2"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=_DEFAULT_INPUT_CSV,
        help=(
            "Путь к CSV (заголовок колонок, разделитель ;). "
            "По умолчанию: out/dm_f101_round_f.csv относительно каталога скрипта."
        ),
    )
    parser.add_argument(
        "--no-truncate",
        action="store_true",
        help="Не очищать таблицу перед загрузкой (по умолчанию TRUNCATE)",
    )
    args = parser.parse_args()

    used_env = load_p14_dotenv()
    if used_env is None:
        log.warning(
            "Файл .env не найден в Project_1_4 и Project_1.1 — используются значения по умолчанию / os.environ"
        )
    else:
        log.info("Загружены переменные из %s", used_env)

    csv_path = args.input
    if not csv_path.is_absolute():
        csv_path = (Path(__file__).resolve().parent / csv_path).resolve()
    if not csv_path.is_file():
        raise SystemExit(f"Файл не найден: {csv_path}")

    cols_sql = ", ".join(f'"{c}"' for c in _F101_COLUMNS)
    copy_sql = f"""
COPY "DM"."DM_F101_ROUND_F_V2" ({cols_sql})
FROM STDIN WITH (FORMAT csv, HEADER true, DELIMITER ';', ENCODING 'UTF8')
"""

    kwargs = postgres_connect_kwargs()
    log.info(
        "Подключение: host=%s port=%s db=%s user=%s",
        kwargs["host"],
        kwargs["port"],
        kwargs["dbname"],
        kwargs["user"],
    )

    conn = psycopg2.connect(**kwargs)
    try:
        conn.autocommit = False
        with conn.cursor() as cur:
            if not args.no_truncate:
                log.info('TRUNCATE "DM"."DM_F101_ROUND_F_V2"')
                cur.execute('TRUNCATE TABLE "DM"."DM_F101_ROUND_F_V2"')
            log.info("Загрузка COPY из %s", csv_path)
            with open(csv_path, "r", encoding="utf-8", newline="") as f:
                cur.copy_expert(copy_sql, f)
        conn.commit()
        log.info("Готово: строки загружены в DM_F101_ROUND_F_V2")
    except Exception:
        conn.rollback()
        log.exception("Ошибка импорта, выполнен ROLLBACK")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
