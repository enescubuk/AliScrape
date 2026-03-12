export function exportToCSV(rows, filename = 'aliscope.csv') {
  const headers = [
    'Ürün Adı', 'Trendyol Fiyatı (₺)', 'Alibaba Fiyatı (₺)', 'Alibaba Fiyatı (¥)',
    'Kâr (₺)', 'Kâr %', 'MOQ', 'Alibaba Linki', 'Trendyol Linki',
  ]

  const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`

  const dataRows = rows.map(r => [
    esc(r.product_name),
    r.trendyol_price,
    r.alibaba_price_try,
    r.alibaba_price_cny,
    r.profit_try,
    r.profit_pct,
    r.alibaba_moq,
    r.alibaba_url,
    r.trendyol_url,
  ])

  const csv = [headers.join(','), ...dataRows.map(r => r.join(','))].join('\n')
  const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}
