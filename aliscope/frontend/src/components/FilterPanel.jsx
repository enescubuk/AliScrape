export default function FilterPanel({ minProfit, onMinProfitChange, resultCount, totalCount }) {
  return (
    <div className="flex flex-wrap items-center gap-4 py-3 px-4 bg-gray-50 border border-gray-200 rounded-lg">
      <div className="flex items-center gap-2">
        <label className="text-sm text-gray-600 whitespace-nowrap">Min kâr %</label>
        <input
          type="number"
          min="0"
          max="100"
          value={minProfit}
          onChange={(e) => onMinProfitChange(Number(e.target.value))}
          className="w-16 border border-gray-300 rounded px-2 py-1 text-sm text-center focus:outline-none focus:border-orange-400"
        />
      </div>
      <p className="text-sm text-gray-500 ml-auto">
        {resultCount} / {totalCount} ürün gösteriliyor
      </p>
    </div>
  )
}
