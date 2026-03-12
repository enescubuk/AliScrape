# AliScope — TASKS

## Faz 1 — Backend Kurulum ✅

- [x] `csv_parser.py` — TrendScope CSV'sini parse eder
- [x] `currency.py` — CNY→TRY döviz kuru (canlı API + fallback)
- [x] `scraper.py` — Playwright ile Alibaba araması + kâr hesabı
- [x] `job_manager.py` — In-memory job state
- [x] `main.py` — FastAPI app, 4 endpoint
- [x] `requirements.txt`

**Kurulum:**
```bash
cd productions/aliscope/backend
pip install -r requirements.txt
playwright install chromium
python main.py
```

## Faz 2 — Frontend ✅

- [x] Vite + React + Tailwind kurulum
- [x] `DropZone.jsx` — CSV drag&drop
- [x] `ProgressBar.jsx` — polling progress
- [x] `ResultsTable.jsx` — sıralanabilir tablo
- [x] `FilterPanel.jsx` — min kâr % filtresi
- [x] `csvExport.js` — CSV indir

**Kurulum:**
```bash
cd productions/aliscope/frontend
npm install
npm run dev
```

## Faz 3 — Test & Ayar

- [ ] Gerçek TrendScope CSV'siyle test et (20+ ürün)
- [ ] Alibaba selector'larını VPN açık doğrula
- [ ] Yanlış eşleşmelerde query temizlemeyi iyileştir
- [ ] Gerekirse AliExpress'e pivot (`aliexpress.com/wholesale?SearchText=`)

## Sorun Giderme

**Alibaba block ederse:**
- `scraper.py`'de URL'yi AliExpress'e değiştir
- Delay'i artır (2–5s)

**Playwright hatası:**
```bash
playwright install chromium --with-deps
```

**CSV kolon hatası:**
- `csv_parser.py`'deki `COLUMN_ALIASES` dict'ine gerçek kolon adını ekle
