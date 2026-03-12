import pandas as pd
from io import BytesIO


# TrendScope CSV'sinin olası kolon adları (farklı versiyon farkı olabilir)
COLUMN_ALIASES = {
    "product_name": ["Ürün Adı", "urun_adi", "Product Name", "name"],
    "price": ["Fiyat", "fiyat", "Price", "price"],
    "review_count": ["Yorum Sayısı", "yorum", "Review Count", "reviews"],
    "favorites": ["Favori Sayısı", "favori", "Favorites", "favorites"],
    "seller": ["Satıcı Adı", "satici", "Seller", "seller"],
    "url": ["Ürün Linki", "link", "URL", "url", "Product Link"],
}


def _find_col(df_cols: list[str], candidates: list[str]) -> str | None:
    for c in candidates:
        if c in df_cols:
            return c
    return None


def parse_csv(content: bytes) -> list[dict]:
    """CSV içeriğini parse eder, normalize edilmiş ürün listesi döner."""
    try:
        df = pd.read_csv(BytesIO(content), encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(BytesIO(content), encoding="latin-1")

    cols = df.columns.tolist()
    mapping = {}
    for key, aliases in COLUMN_ALIASES.items():
        found = _find_col(cols, aliases)
        if found:
            mapping[key] = found

    if "product_name" not in mapping:
        raise ValueError(f"CSV'de ürün adı kolonu bulunamadı. Kolonlar: {cols}")

    products = []
    for _, row in df.iterrows():
        name = str(row.get(mapping["product_name"], "")).strip()
        if not name:
            continue

        price_raw = row.get(mapping.get("price", ""), 0)
        try:
            price = float(str(price_raw).replace(",", ".").replace("₺", "").strip())
        except (ValueError, TypeError):
            price = 0.0

        products.append({
            "product_name": name,
            "trendyol_price": price,
            "trendyol_url": str(row.get(mapping.get("url", ""), "")).strip(),
            "seller": str(row.get(mapping.get("seller", ""), "")).strip(),
            "review_count": int(row.get(mapping.get("review_count", ""), 0) or 0),
            "favorites": int(row.get(mapping.get("favorites", ""), 0) or 0),
        })

    return products
