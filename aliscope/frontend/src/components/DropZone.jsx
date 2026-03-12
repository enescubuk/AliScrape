import { useRef, useState } from 'react'

export default function DropZone({ onFile, disabled }) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)
  const [fileName, setFileName] = useState('')

  function handleFile(file) {
    if (!file || !file.name.endsWith('.csv')) return
    setFileName(file.name)
    onFile(file)
  }

  function onDrop(e) {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    handleFile(file)
  }

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      onClick={() => !disabled && inputRef.current?.click()}
      className={`
        border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors
        ${dragging ? 'border-orange-400 bg-orange-50' : 'border-gray-300 hover:border-orange-300 hover:bg-gray-50'}
        ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
      `}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".csv"
        className="hidden"
        onChange={(e) => handleFile(e.target.files?.[0])}
        disabled={disabled}
      />
      {fileName ? (
        <div>
          <p className="text-sm font-medium text-gray-700">{fileName}</p>
          <p className="text-xs text-gray-400 mt-1">Farklı dosya seçmek için tıkla</p>
        </div>
      ) : (
        <div>
          <p className="text-sm text-gray-500">TrendScope CSV'sini buraya sürükle veya tıkla</p>
          <p className="text-xs text-gray-400 mt-1">.csv formatı</p>
        </div>
      )}
    </div>
  )
}
