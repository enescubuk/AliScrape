import { useState, useRef } from 'react'
import DropZone from './components/DropZone'
import ProgressBar from './components/ProgressBar'
import ResultsTable from './components/ResultsTable'

const POLL_INTERVAL = 2000 // ms

export default function App() {
  const [file, setFile] = useState(null)
  const [scanning, setScanning] = useState(false)
  const [progress, setProgress] = useState({ processed: 0, total: 0 })
  const [results, setResults] = useState([])
  const [rate, setRate] = useState(null)
  const [error, setError] = useState('')
  const pollRef = useRef(null)

  function clearState() {
    setError('')
    setResults([])
    setProgress({ processed: 0, total: 0 })
  }

  async function handleScan() {
    if (!file) return
    clearState()
    setScanning(true)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch('/api/scan', { method: 'POST', body: formData })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Sunucu hatası')
      }
      const data = await res.json()
      const { job_id, total, rate: fetchedRate } = data
      setRate(fetchedRate)
      setProgress({ processed: 0, total })
      startPolling(job_id, total)
    } catch (err) {
      setError(err.message)
      setScanning(false)
    }
  }

  function startPolling(job_id, total) {
    pollRef.current = setInterval(async () => {
      try {
        const res = await fetch(`/api/progress/${job_id}`)
        const data = await res.json()
        setProgress({ processed: data.processed, total: data.total })

        if (data.status === 'done') {
          stopPolling()
          await fetchResults(job_id)
        } else if (data.status === 'error') {
          stopPolling()
          setError(data.error || 'Tarama sırasında hata oluştu')
          setScanning(false)
        }
      } catch {
        // ağ hatası olsa bile polling'i durdurma
      }
    }, POLL_INTERVAL)
  }

  function stopPolling() {
    if (pollRef.current) {
      clearInterval(pollRef.current)
      pollRef.current = null
    }
  }

  async function fetchResults(job_id) {
    try {
      const res = await fetch(`/api/results/${job_id}`)
      const data = await res.json()
      setResults(data.results || [])
    } catch (err) {
      setError('Sonuçlar alınamadı')
    } finally {
      setScanning(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">AliScope</h1>
          <p className="text-sm text-gray-500 mt-1">TrendScope CSV → Alibaba kâr analizi</p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <DropZone onFile={setFile} disabled={scanning} />

          <div className="mt-4 flex items-center gap-3">
            <button
              onClick={handleScan}
              disabled={!file || scanning}
              className="bg-orange-500 hover:bg-orange-600 disabled:opacity-40 disabled:cursor-not-allowed
                         text-white font-medium px-6 py-2 rounded-lg transition-colors"
            >
              {scanning ? 'Taranıyor...' : 'Tara'}
            </button>
            {scanning && (
              <span className="text-sm text-gray-400">
                Taramayı durdurmak için sayfayı yenile
              </span>
            )}
          </div>

          {scanning && (
            <ProgressBar processed={progress.processed} total={progress.total} />
          )}

          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600">
              {error}
            </div>
          )}
        </div>

        <ResultsTable results={results} rate={rate} />
      </div>
    </div>
  )
}
