from database import initialize_database


if __name__ == "__main__":
    initialize_database(reset=True)
    print("DuckDB 테이블 생성 및 샘플 데이터 삽입 완료")
