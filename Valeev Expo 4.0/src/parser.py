#!/usr/bin/env python3
"""
Парсер цен товаров с HTML-страницы каталога.
Использование:
    python parser.py <url> <output.csv>
"""
import argparse
import csv
import sys
from typing import List, Dict

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PriceParser/1.0)"
}


def fetch_html(url: str, timeout: int = 10) -> str:
    """Загружает HTML по URL. Бросает requests.RequestException при ошибке."""
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def parse_products(html: str, base_url: str = "") -> List[Dict[str, str]]:
    """
    Извлекает товары из HTML.
    Ожидаемая разметка: элементы с классом 'product', внутри:
      - .product-name — название
      - .product-price — цена
      - a.product-link — ссылка
    """
    soup = BeautifulSoup(html, "html.parser")
    items = soup.select(".product")
    products = []
    for item in items:
        name_el = item.select_one(".product-name")
        price_el = item.select_one(".product-price")
        link_el = item.select_one("a.product-link")

        name = name_el.get_text(strip=True) if name_el else ""
        price = price_el.get_text(strip=True) if price_el else ""
        href = link_el.get("href", "") if link_el else ""

        if href and base_url and not href.startswith("http"):
            href = base_url.rstrip("/") + "/" + href.lstrip("/")

        if name or price:
            products.append({"name": name, "price": price, "url": href})
    return products


def save_csv(products: List[Dict[str, str]], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "price", "url"])
        writer.writeheader()
        writer.writerows(products)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Парсер цен товаров в CSV")
    parser.add_argument("url", help="URL страницы каталога")
    parser.add_argument("output", help="Путь к выходному CSV")
    args = parser.parse_args(argv)

    try:
        html = fetch_html(args.url)
    except requests.RequestException as e:
        print(f"Ошибка загрузки: {e}", file=sys.stderr)
        return 1

    products = parse_products(html, base_url=args.url)
    if not products:
        print("Товары не найдены.", file=sys.stderr)
        return 2

    save_csv(products, args.output)
    print(f"Сохранено {len(products)} товаров в {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())