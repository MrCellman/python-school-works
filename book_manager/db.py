import pymysql
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT, DB_CHARSET


def get_connection():
    """获取数据库连接"""
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        port=DB_PORT,
        charset=DB_CHARSET,
    )


def add_book(title, author, year, publisher):
    """添加一本书，参数均为字符串（year 虽然是数字，但这里传字符串也行）"""
    conn = get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            sql = "INSERT INTO books (title, author, year, publisher) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (title, author, year, publisher))
        conn.commit()
        print("添加成功")
    except Exception as e:
        print(f"添加失败：{e}")
    finally:
        conn.close()


def delete_book(book_id):
    """根据 id 删除书籍"""
    conn = get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            sql = "DELETE FROM books WHERE id = %s"
            cursor.execute(sql, (book_id,))
        conn.commit()
        if cursor.rowcount > 0:
            print("删除成功")
        else:
            print("未找到该书")
    except Exception as e:
        print(f"删除失败：{e}")
    finally:
        conn.close()


def update_book(book_id, title, author, year, publisher):
    """根据 id 修改书籍信息"""
    conn = get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            sql = "UPDATE books SET title=%s, author=%s, year=%s, publisher=%s WHERE id=%s"
            cursor.execute(sql, (title, author, year, publisher, book_id))
        conn.commit()
        if cursor.rowcount > 0:
            print("修改成功")
        else:
            print("未找到该书")
    except Exception as e:
        print(f"修改失败：{e}")
    finally:
        conn.close()


def get_all_books():
    """返回所有书籍的列表，每个元素是字典"""
    conn = get_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM books")
            result = cursor.fetchall()
        return result
    finally:
        conn.close()


# 测试代码
# if __name__ == '__main__':
#     # 添加测试书
#     # add_book("测试书名", "测试作者", 2024, "测试出版社")
#
#     # 删除测试书(根据id)
#     # delete_book("1")
#
#     # 修改测试书
#     # update_book("","","","","")
#
#     # 查看所有书
#     books = get_all_books()
#     for b in books:
#         print(b)
