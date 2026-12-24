import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from parser import parse_products, save_csv

SAMPLE_HTML = """
<html><body>
  <div class="product">
    <span class="product-name">Ноутбук A</span>
    <span class="product-price">55000 ₽</span>
    <a class="product-link" href="/item/1">Подробнее</a>
  </div>
  <div class="product">
    <span class="product-name">Мышь B</span>
    <span class="product-price">1200 ₽</span>
    <a class="product-link" href="https://example.com/item/2">Подробнее</a>
  </div>
  <div class="product">
    <span class="product-name"></span>
    <span class="product-price"></span>
  </div>
</body></html>
"""


def test_parse_products():
    products = parse_products(SAMPLE_HTML, base_url="https://example.com")
    assert len(products) == 2
    assert products[0]["name"] == "Ноутбук A"
    assert products[0]["price"] == "55000 ₽"
    assert products[0]["url"] == "https://example.com/item/1"
    assert products[1]["url"] == "https://example.com/item/2"


def test_parse_empty_html():
    products = parse_products("<html><body></body></html>")
    assert products == []


def test_save_csv(tmp_path):
    products = [{"name": "X", "price": "10", "url": "http://x"}]
    out = tmp_path / "out.csv"
    save_csv(products, str(out))
    content = out.read_text(encoding="utf-8")
    assert "name,price,url" in content
    assert "X,10,http://x" in content