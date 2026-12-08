import csv
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

def scrape_page(url):
    """抓取单页，返回书籍字典列表"""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    books = []
    for card in soup.select("article.product_pod"):
        books.append({
            "title": card.select_one("h3 a")["title"],
            "price": card.select_one("p.price_color").text.strip(),
            "rating": card.select_one("p.star-rating")["class"][1],  # 如 "Three"
            "availability": card.select_one("p.instock.availability").text.strip(),
        })
    return books

def main():
    all_books = []
    # books.toscrape 共 50 页，每页 20 本
    for page in range(1, 51):
        url = BASE_URL.format(page)
        print(f"抓取第 {page} 页 ...")
        all_books.extend(scrape_page(url))

    # 保存为 CSV
    with open("books.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "availability"])
        writer.writeheader()
        writer.writerows(all_books)

    print(f"共抓取 {len(all_books)} 本书，已保存到 books.csv")

if __name__ == "__main__":
    main()