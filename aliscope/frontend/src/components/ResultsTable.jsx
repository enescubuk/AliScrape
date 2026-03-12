import { useState } from 'react'
import { exportToCSV } from '../utils/csvExport'
import FilterPanel from './FilterPanel'

const COLUMNS = [
  { key: 'product_name', label: 'Ürün Adı' },
  { key: 'trendyol_price', label: 'Trendyol (₺)' },
  { key: 'alibaba_price_try', label: 'Alibaba (₺)' },
  { key: 'alibaba_price_cny', label: 'Alibaba (¥)' },
  { key: 'profit_try', label: 'Kâr (₺)' },
  { key: 'profit_pct', label: 'Kâr %' },
  { key: 'alibaba_moq', label: 'MOQ' },
]

export default function ResultsTable({ results, rate }) {
  const [sortKey, setSortKey] = useState('profit_pct')
  const [sortDir, setSortDir] = useState('desc')
  const [minProfit, setMinProfit] = useState(0)

  if (!results.length) return null

  const filtered = results.filter(r => r.profit_pct >= minProfit)

  const sorted = [...filtered].sort((a, b) => {
    const av = a[sortKey]
    const bv = b[sortKey]
    if (typeof av === 'string') return sortDir === 'asc' ? av.localeCompare(bv) : bv.localeCompare(av)
    return sortDir === 'asc' ? av - bv : bv - av
  })

  const toggleSort = (key) => {
    if (sortKey === key) setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    else { setSortKey(key); setSortDir('desc') }
  }

  const arrow = (key) => sortKey === key ? (sortDir === 'asc' ? ' ↑' : ' ↓') : ''

  const profitColor = (pct) => {
    if (pct >= 60) return 'text-green-600 font-semibold'
    if (pct >= 30) return 'text-yellow-600'
    if (pct > 0) return 'text-gray-600'
    return 'text-red-500'
  }

  return (
    <div className="mt-6 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-500">
          {results.length} ürün tarandı · Kur: 1 ¥ = {rate?.toFixed(2)} ₺
        </p>
        <button
          onClick={() => exportToCSV(sorted)}
          className="text-sm bg-green-600 hover:bg-green-700 text-white px-4 py-1.5 rounded-lg transition-colors"
        >
          CSV İndir
        </button>
      </div>

      <FilterPanel
        minProfit={minProfit}
        onMinProfitChange={setMinProfit}
        resultCount={sorted.length}
        totalCount={results.length}
      />

      <div className="overflow-x-auto rounded-lg border border-gray-200">
        <table className="min-w-full text-sm">
          <thead className="bg-gray-50 text-gray-600 uppercase text-xs">
            <tr>
              <th className="px-3 py-2 text-left">#</th>
              {COLUMNS.map(col => (
                <th
                  key={col.key}
                  onClick={() => toggleSort(col.key)}
                  className="px-3 py-2 text-left cursor-pointer hover:bg-gray-100 select-none whitespace-nowrap"
                >
                  {col.label}{arrow(col.key)}
                </th>
              ))}
              <th className="px-3 py-2 text-left">Alibaba</th>
              <th className="px-3 py-2 text-left">Trendyol</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {sorted.map((r, i) => (
              <tr key={i} className="hover:bg-orange-50 transition-colors">
                <td className="px-3 py-2 text-gray-400">{i + 1}</td>
                <td className="px-3 py-2 font-medium text-gray-800 max-w-xs truncate" title={r.product_name}>
                  {r.product_name}
                </td>
                <td className="px-3 py-2 text-gray-700">{r.trendyol_price.toFixed(2)}</td>
                <td className="px-3 py-2 text-gray-700">
                  {r.alibaba_price_try > 0 ? r.alibaba_price_try.toFixed(2) : <span className="text-gray-300">—</span>}
                </td>
                <td className="px-3 py-2 text-gray-500">
                  {r.alibaba_price_cny > 0 ? `¥${r.alibaba_price_cny.toFixed(2)}` : <span className="text-gray-300">—</span>}
                </td>
                <td className={`px-3 py-2 ${r.profit_try > 0 ? 'text-gray-700' : 'text-gray-300'}`}>
                  {r.profit_try > 0 ? r.profit_try.toFixed(2) : '—'}
                </td>
                <td className={`px-3 py-2 ${profitColor(r.profit_pct)}`}>
                  {r.profit_pct > 0 ? `${r.profit_pct}%` : '—'}
                </td>
                <td className="px-3 py-2 text-gray-500">
                  {r.alibaba_moq > 0 ? r.alibaba_moq : '—'}
                </td>
                <td className="px-3 py-2">
                  {r.alibaba_url ? (
                    <a href={r.alibaba_url} target="_blank" rel="noreferrer"
                       className="text-blue-500 hover:underline text-xs">
                      Aç
                    </a>
                  ) : <span className="text-gray-300">—</span>}
                </td>
                <td className="px-3 py-2">
                  {r.trendyol_url ? (
                    <a href={r.trendyol_url} target="_blank" rel="noreferrer"
                       className="text-orange-500 hover:underline text-xs">
                      Aç
                    </a>
                  ) : <span className="text-gray-300">—</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
