import duckdb


JOIN_SQL = """
SELECT
    rr.run_id,
    c.char_name,
    e.enemy_name,
    ca.card_name,
    re.relic_name,
    CASE WHEN rr.is_cleared THEN 'cleared' ELSE 'failed' END AS result
FROM run_record rr
LEFT JOIN character c ON rr.char_id = c.char_id
LEFT JOIN enemy e ON rr.enemy_id = e.enemy_id
LEFT JOIN run_card rc ON rr.run_id = rc.run_id
LEFT JOIN card ca ON rc.card_id = ca.card_id
LEFT JOIN run_relic rre ON rr.run_id = rre.run_id
LEFT JOIN relic re ON rre.relic_id = re.relic_id
WHERE rr.run_id = ?
ORDER BY ca.card_name, re.relic_name
"""


def main() -> None:
    con = duckdb.connect("sts2_tracker.duckdb")
    print("TABLES")
    print(con.execute("SHOW TABLES").fetchdf())
    print("\nROW COUNTS")
    print(
        con.execute(
            """
            SELECT 'character' AS table_name, COUNT(*) AS row_count FROM character
            UNION ALL SELECT 'enemy', COUNT(*) FROM enemy
            UNION ALL SELECT 'card', COUNT(*) FROM card
            UNION ALL SELECT 'relic', COUNT(*) FROM relic
            UNION ALL SELECT 'run_record', COUNT(*) FROM run_record
            UNION ALL SELECT 'run_card', COUNT(*) FROM run_card
            UNION ALL SELECT 'run_relic', COUNT(*) FROM run_relic
            """
        ).fetchdf()
    )
    print("\nIMAGE PATH SAMPLE")
    print(con.execute("SELECT char_name, image_path FROM character LIMIT 3").fetchdf())
    print("\nLEFT JOIN RESULT")
    run_id = con.execute("SELECT run_id FROM run_record ORDER BY play_date DESC, run_id DESC LIMIT 1").fetchone()
    if run_id is None:
        print("No run_record rows found.")
    else:
        print(con.execute(JOIN_SQL, (run_id[0],)).fetchdf())


if __name__ == "__main__":
    main()
