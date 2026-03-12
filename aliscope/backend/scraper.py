import asyncio
import random
import re

from playwright.async_api import async_playwright, Page
from playwright_stealth import Stealth

# Türkçe stopword'ler — query temizleme için
TR_STOPWORDS = {
    "ve", "ile", "için", "veya", "ya", "da", "de", "ki", "bu", "bir", "çok",
    "adet", "cm", "kg", "gr", "ml", "lt", "mt", "mm", "set", "li", "lı", "lu",
    "lü", "lik", "lık", "luk", "lük", "li", "den", "dan", "den", "tan", "ten",
    "te", "ta", "ya", "ye", "ın", "in", "un", "ün", "nın", "nin", "nun", "nün",
}

STEALTH = Stealth()


def clean_query(product_name: str) -> str:
    """Ürün adını Alibaba aramasına uygun hale getirir."""
    # Parantez içini kaldır
    name = re.sub(r"\(.*?\)", "", product_name)
    # Özel karakterleri boşlukla değiştir
    name = re.sub(r"[^\w\s]", " ", name)
    # Sayı+birim kombinasyonlarını kaldır (örn: 50cm, 2kg)
    name = re.sub(r"\d+\s*(?:cm|mm|kg|gr|ml|lt|mt|adet|m|l|g)\b", "", name, flags=re.IGNORECASE)
    # Stopword'leri kaldır
    words = name.split()
    filtered = [w for w in words if w.lower() not in TR_STOPWORDS and len(w) > 1]
    # Maksimum 5 kelime al
    query = " ".join(filtered[:5])
    return query.strip()


async def search_alibaba(page: Page, query: str) -> list[dict]:
    """Tek bir Playwright page ile Alibaba araması yapar, ilk 3 sonucu döner."""
    url = f"https://www.alibaba.com/trade/search?SearchText={query.replace(' ', '+')}&IndexArea=product_en"

    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=20000)
        await asyncio.sleep(random.uniform(1.5, 3.0))

        # Ürün kartlarını bul
        cards = await page.query_selector_all(".organic-list-offer__content, .fy23-search-card, [data-content='true']")
        if not cards:
            # Alternatif selector dene
            cards = await page.query_selector_all(".organic-list-offer, .search-card-e-offer-title")

        results = []
        for card in cards[:3]:
            try:
                result = await _parse_card(page, card, url)
                if result:
                    results.append(result)
            except Exception:
                continue

        # Hiç bulamazsa genel selector dene
        if not results:
            results = await _fallback_parse(page, url)

        return results

    except Exception as e:
        return []


async def _parse_card(page, card, base_url: str) -> dict | None:
    """Tek ürün kartından veri çeker."""
    # Ürün başlığı
    title_el = await card.query_selector(
        ".search-card-e-offer-title, .organic-list-offer__title, h2, [class*='title']"
    )
    title = (await title_el.inner_text()).strip() if title_el else ""
    if not title:
        return None

    # Fiyat
    price_el = await card.query_selector(
        "[class*='price'], .organic-list-offer__price-main, .search-card-e-price-main"
    )
    price_text = (await price_el.inner_text()).strip() if price_el else ""
    price_cny = _extract_price(price_text)

    # MOQ
    moq_el = await card.query_selector("[class*='moq'], [class*='min-order'], .search-card-e-moq")
    moq_text = (await moq_el.inner_text()).strip() if moq_el else "1"
    moq = _extract_moq(moq_text)

    # Link
    link_el = await card.query_selector("a")
    href = await link_el.get_attribute("href") if link_el else ""
    if href and href.startswith("//"):
        href = "https:" + href
    elif href and not href.startswith("http"):
        href = "https://www.alibaba.com" + href

    return {
        "title": title[:120],
        "price_cny": price_cny,
        "moq": moq,
        "url": href,
    }


async def _fallback_parse(page, base_url: str) -> list[dict]:
    """Genel selector ile fallback arama."""
    results = []
    try:
        # Tüm linkleri tara
        links = await page.query_selector_all("a[href*='/product-detail/']")
        for link in links[:3]:
            href = await link.get_attribute("href") or ""
            text = (await link.inner_text()).strip()
            if text and len(text) > 5:
                if href.startswith("//"):
                    href = "https:" + href
                results.append({
                    "title": text[:120],
                    "price_cny": 0.0,
                    "moq": 1,
                    "url": href,
                })
    except Exception:
        pass
    return results


def _extract_price(text: str) -> float:
    """Fiyat metninden float değer çıkarır. CNY/USD/¥ öneklerini temizler."""
    # Sayı aralıklarında en küçüğü al (örn: "¥5.00 - ¥15.00" → 5.0)
    numbers = re.findall(r"[\d,]+\.?\d*", text.replace(",", ""))
    if numbers:
        try:
            return float(numbers[0])
        except ValueError:
            pass
    return 0.0


def _extract_moq(text: str) -> int:
    """MOQ metninden integer çıkarır."""
    numbers = re.findall(r"\d+", text)
    if numbers:
        try:
            return int(numbers[0])
        except ValueError:
            pass
    return 1


async def run_scraper(products: list[dict], rate: float, job: dict):
    """
    Tüm ürünleri Alibaba'da arar, kâr hesaplar.
    job dict'ini in-place günceller: job['results'], job['processed'], job['status']
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            ),
            locale="en-US",
        )
        page = await context.new_page()
        await STEALTH.apply_stealth_async(page)

        try:
            for i, product in enumerate(products):
                query = clean_query(product["product_name"])
                alibaba_results = await search_alibaba(page, query)

                if alibaba_results:
                    best = alibaba_results[0]
                    alibaba_price_try = round(best["price_cny"] * rate, 2)
                    trendyol_price = product["trendyol_price"]

                    if trendyol_price > 0 and alibaba_price_try > 0:
                        profit_try = round(trendyol_price - alibaba_price_try, 2)
                        profit_pct = round((profit_try / trendyol_price) * 100, 1)
                    else:
                        profit_try = 0.0
                        profit_pct = 0.0

                    job["results"].append({
                        **product,
                        "query_used": query,
                        "alibaba_title": best["title"],
                        "alibaba_price_cny": best["price_cny"],
                        "alibaba_price_try": alibaba_price_try,
                        "alibaba_moq": best["moq"],
                        "alibaba_url": best["url"],
                        "profit_try": profit_try,
                        "profit_pct": profit_pct,
                        "rate_used": rate,
                    })
                else:
                    job["results"].append({
                        **product,
                        "query_used": query,
                        "alibaba_title": "",
                        "alibaba_price_cny": 0.0,
                        "alibaba_price_try": 0.0,
                        "alibaba_moq": 0,
                        "alibaba_url": "",
                        "profit_try": 0.0,
                        "profit_pct": 0.0,
                        "rate_used": rate,
                    })

                job["processed"] = i + 1
                await asyncio.sleep(random.uniform(1.0, 2.5))

        finally:
            await browser.close()
            job["status"] = "done"
