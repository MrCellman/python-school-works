import csv
import pymysql

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "GZjw2sc@4234",
    "database": "scraper_db",
    "charset": "utf8mb4",
}

def upload_csv_to_mysql(csv_path):
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            # 先清空旧数据（可选，避免重复导入）
            cursor.execute("TRUNCATE TABLE books")

            with open(csv_path, newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                rows = [
                    (r["title"], r["price"], r["rating"], r["availability"])
                    for r in reader
                ]

            sql = "INSERT INTO books (title, price, rating, availability) VALUES (%s, %s, %s, %s)"
            # executemany 批量插入，比逐条 insert 快得多
            cursor.executemany(sql, rows)
        conn.commit()
        print(f"成功写入 {len(rows)} 条记录")
    except Exception as e:
        conn.rollback()
        print("写入失败，已回滚：", e)
    finally:
        conn.close()

if __name__ == "__main__":
    upload_csv_to_mysql("books.csv")