# AliScope — TECH_SPEC

## Özet
TrendScope CSV çıktısını alır, her ürünü Alibaba'da aratır, kâr marjı hesaplar.

## Stack
- **Backend:** Python 3.11+ · FastAPI · Uvicorn
- **Scraping:** Playwright (async) + playwright-stealth
- **CSV parse:** pandas
- **Frontend:** React 19 · Vite · Tailwind CSS v4

## Mimari

```
[Browser] → React (port 5173) → Vite proxy → FastAPI (port 8000)
                                                  ↓
                                           Playwright → Alibaba.com
```

Scraping asenkron arka planda çalışır; frontend 2s'de bir `/api/progress/{job_id}` ile polling yapar.

## API Endpoint'leri

| Method | Path | Giriş | Çıkış |
|--------|------|-------|-------|
| GET | `/health` | — | `{status: "ok"}` |
| POST | `/api/scan` | multipart/form-data CSV | `{job_id, total, rate}` |
| GET | `/api/progress/{job_id}` | — | `{status, processed, total, error}` |
| GET | `/api/results/{job_id}` | — | `{status, results[], total}` |

## Veri Modeli (sonuç satırı)

```json
{
  "product_name": "Spor Çorap",
  "trendyol_price": 299.90,
  "trendyol_url": "https://...",
  "query_used": "Spor Çorap",
  "alibaba_title": "Sport Socks Cotton",
  "alibaba_price_cny": 15.0,
  "alibaba_price_try": 67.5,
  "alibaba_moq": 12,
  "alibaba_url": "https://...",
  "profit_try": 232.40,
  "profit_pct": 77.5,
  "rate_used": 4.5
}
```

## Döviz Kuru
- Primary: `api.exchangerate-api.com/v4/latest/CNY` (ücretsiz, 1500 req/ay)
- Fallback: `1 CNY = 4.5 TRY` (sabit)
- Cache: 1 saat in-memory

## Alibaba Scraping
- URL: `alibaba.com/trade/search?SearchText={query}`
- Stealth + rastgele delay 1–3s
- İlk 3 sonuç çekilir, en ucuzu ana sonuç
- Query temizleme: Türkçe stopword kaldır, max 5 kelime

## Dosya Yapısı

```
productions/aliscope/
├── TECH_SPEC.md
├── TASKS.md
├── backend/
│   ├── main.py
│   ├── scraper.py
│   ├── csv_parser.py
│   ├── currency.py
│   ├── job_manager.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── main.jsx
    │   ├── index.css
    │   ├── components/
    │   │   ├── DropZone.jsx
    │   │   ├── ProgressBar.jsx
    │   │   ├── ResultsTable.jsx
    │   │   └── FilterPanel.jsx
    │   └── utils/csvExport.js
    ├── index.html
    ├── vite.config.js
    └── package.json
```
