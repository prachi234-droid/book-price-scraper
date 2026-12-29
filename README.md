# Book Price Scraper

Collects title, price, rating, stock status and link for books on
[books.toscrape.com](https://books.toscrape.com), a site built for scraping practice.
Saves the results to CSV and SQLite and compares average price by rating.

## Run
    pip install -r requirements.txt
    python scraper.py

## How it works
1. Requests downloads each page.
2. BeautifulSoup extracts the fields.
3. The script follows the "next" link until the last page.
4. pandas removes duplicates, saves the data and summarises it.
