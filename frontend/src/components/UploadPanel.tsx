import React, { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, X, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { uploadDocument } from '../api/documents'
import { Document } from '../types'
import { clsx } from 'clsx'

interface UploadPanelProps {
  onUploadSuccess: (doc: Document) => void
}

interface FileItem {
  file: File
  status: 'pending' | 'uploading' | 'done' | 'error'
  progress: number
  error?: string
  result?: Document
}

export default function UploadPanel({ onUploadSuccess }: UploadPanelProps) {
  const [files, setFiles] = useState<FileItem[]>([])

  const onDrop = useCallback((accepted: File[]) => {
    const newItems: FileItem[] = accepted.map((f) => ({
      file: f,
      status: 'pending',
      progress: 0,
    }))
    setFiles((prev) => [...prev, ...newItems])
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    multiple: true,
  })

  const uploadAll = async () => {
    const pending = files.filter((f) => f.status === 'pending')
    for (const item of pending) {
      setFiles((prev) =>
        prev.map((f) => (f.file === item.file ? { ...f, status: 'uploading', progress: 0 } : f))
      )
      try {
        const result = await uploadDocument(item.file, (pct) => {
          setFiles((prev) =>
            prev.map((f) => (f.file === item.file ? { ...f, progress: pct } : f))
          )
        })
        setFiles((prev) =>
          prev.map((f) =>
            f.file === item.file ? { ...f, status: 'done', progress: 100, result } : f
          )
        )
        onUploadSuccess(result)
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : 'Upload failed'
        setFiles((prev) =>
          prev.map((f) => (f.file === item.file ? { ...f, status: 'error', error: msg } : f))
        )
      }
    }
  }

  const removeFile = (file: File) => {
    setFiles((prev) => prev.filter((f) => f.file !== file))
  }

  const hasPending = files.some((f) => f.status === 'pending')

  return (
    <div className="p-4 border-b border-gray-800 bg-gray-950 animate-fade-in">
      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-colors',
          isDragActive
            ? 'border-blue-500 bg-blue-950/30'
            : 'border-gray-700 hover:border-gray-600 hover:bg-gray-900'
        )}
      >
        <input {...getInputProps()} />
        <Upload className="w-8 h-8 text-gray-500 mx-auto mb-2" />
        <p className="text-sm text-gray-400">
          {isDragActive ? 'Drop PDFs here...' : 'Drag & drop PDFs or click to browse'}
        </p>
        <p className="text-xs text-gray-600 mt-1">Max 50 MB per file</p>
      </div>

      {/* File List */}
      {files.length > 0 && (
        <div className="mt-3 space-y-2">
          {files.map((item, i) => (
            <div key={i} className="flex items-center gap-3 bg-gray-900 rounded-lg p-2.5">
              <div className="flex-1 min-w-0">
                <p className="text-xs text-gray-300 truncate">{item.file.name}</p>
                {item.status === 'uploading' && (
                  <div className="mt-1 bg-gray-800 rounded-full h-1">
                    <div
                      className="bg-blue-500 h-1 rounded-full transition-all"
                      style={{ width: `${item.progress}%` }}
                    />
                  </div>
                )}
                {item.status === 'error' && (
                  <p className="text-xs text-red-400 mt-0.5">{item.error}</p>
                )}
              </div>
              <div className="flex-shrink-0">
                {item.status === 'pending' && (
                  <button onClick={() => removeFile(item.file)} className="text-gray-600 hover:text-gray-400">
                    <X className="w-4 h-4" />
                  </button>
                )}
                {item.status === 'uploading' && <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />}
                {item.status === 'done' && <CheckCircle className="w-4 h-4 text-green-400" />}
                {item.status === 'error' && <AlertCircle className="w-4 h-4 text-red-400" />}
              </div>
            </div>
          ))}

          {hasPending && (
            <button onClick={uploadAll} className="btn-primary w-full text-sm mt-2">
              Upload {files.filter((f) => f.status === 'pending').length} file(s)
            </button>
          )}
        </div>
      )}
    </div>
  )
}
