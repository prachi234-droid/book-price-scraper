"""Scrape books.toscrape.com, save the data to CSV and SQLite, print a summary."""
import sqlite3
import time
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

START_URL = "https://books.toscrape.com/catalogue/page-1.html"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_page(html, page_url):
    """Return the books on one page and the next page's URL (or None)."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        price = card.select_one(".price_color").text
        books.append({
            "title": link["title"],
            "price_gbp": float(price.split("£")[-1]),
            "rating": RATINGS[card.select_one("p.star-rating")["class"][1]],
            "in_stock": "In stock" in card.select_one(".availability").text,
            "url": urljoin(page_url, link["href"]),
        })
    next_link = soup.select_one("li.next a")
    return books, urljoin(page_url, next_link["href"]) if next_link else None


def scrape(url=START_URL):
    session = requests.Session()
    books = []
    while url:
        response = session.get(url, timeout=15)
        response.raise_for_status()
        response.encoding = "utf-8"
        found, url = parse_page(response.text, url)
        books += found
        print(f"Collected {len(books)} books")
        time.sleep(0.5)  # be polite to the server
    return books


def main():
    df = pd.DataFrame(scrape()).drop_duplicates(subset="url")
    df.to_csv("books.csv", index=False)
    with sqlite3.connect("books.db") as conn:
        df.to_sql("books", conn, if_exists="replace", index=False)
    print(f"\nTotal books: {len(df)}")
    print(f"Average price: £{df.price_gbp.mean():.2f}")
    print("\nAverage price by rating:")
    print(df.groupby("rating").price_gbp.mean().round(2))


if __name__ == "__main__":
    main()
