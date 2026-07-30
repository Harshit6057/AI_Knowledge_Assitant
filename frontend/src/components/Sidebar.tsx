import React from 'react'
import { Brain, FileText, MessageSquare, Plus, Trash2, Clock } from 'lucide-react'
import { Document, Session } from '../types'
import { clsx } from 'clsx'

interface SidebarProps {
  documents: Document[]
  sessions: Session[]
  currentSessionId: string
  onNewChat: () => void
  onSelectSession: (id: string) => void
  onDeleteDocument: (id: number) => void
  isUploadOpen: boolean
  onToggleUpload: () => void
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

export default function Sidebar({
  documents,
  sessions,
  currentSessionId,
  onNewChat,
  onSelectSession,
  onDeleteDocument,
  isUploadOpen,
  onToggleUpload,
}: SidebarProps) {
  return (
    <aside className="w-64 flex-shrink-0 bg-gray-900 border-r border-gray-800 flex flex-col h-screen">
      {/* Logo */}
      <div className="p-4 border-b border-gray-800">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <Brain className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-semibold text-white leading-tight">AI Knowledge Hub</h1>
            <p className="text-xs text-gray-500">Enterprise RAG</p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="p-3 space-y-2">
        <button onClick={onNewChat} className="btn-primary w-full flex items-center gap-2 justify-center text-sm">
          <Plus className="w-4 h-4" /> New Chat
        </button>
        <button
          onClick={onToggleUpload}
          className={clsx(
            'w-full flex items-center gap-2 justify-center text-sm px-4 py-2 rounded-lg border transition-colors',
            isUploadOpen
              ? 'bg-blue-950 border-blue-700 text-blue-300'
              : 'border-gray-700 text-gray-400 hover:text-gray-100 hover:border-gray-600'
          )}
        >
          <FileText className="w-4 h-4" /> Upload Documents
        </button>
      </div>

      {/* Documents */}
      <div className="flex-1 overflow-y-auto">
        <div className="px-3 py-2">
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-2">
            Documents ({documents.length})
          </p>
          {documents.length === 0 ? (
            <p className="text-xs text-gray-600 italic px-1">No documents uploaded</p>
          ) : (
            <ul className="space-y-1">
              {documents.map((doc) => (
                <li
                  key={doc.id}
                  className="group flex items-start gap-2 p-2 rounded-lg hover:bg-gray-800 transition-colors"
                >
                  <FileText className="w-4 h-4 text-blue-400 mt-0.5 flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <p className="text-xs text-gray-300 truncate">{doc.filename}</p>
                    <p className="text-xs text-gray-600">
                      {doc.page_count}p · {formatBytes(doc.file_size)}
                    </p>
                    <span
                      className={clsx('inline-block text-xs px-1.5 py-0.5 rounded mt-0.5', {
                        'bg-green-900 text-green-400': doc.status === 'ready',
                        'bg-yellow-900 text-yellow-400': doc.status === 'processing',
                        'bg-red-900 text-red-400': doc.status === 'error',
                      })}
                    >
                      {doc.status}
                    </span>
                  </div>
                  <button
                    onClick={(e) => { e.stopPropagation(); onDeleteDocument(doc.id) }}
                    className="flex-shrink-0 p-1 rounded text-gray-600 hover:text-red-400 hover:bg-red-950 transition-colors mt-0.5"
                    title="Delete document"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Chat History */}
        {sessions.length > 0 && (
          <div className="px-3 py-2 mt-2 border-t border-gray-800">
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-2 flex items-center gap-1">
              <Clock className="w-3 h-3" /> History
            </p>
            <ul className="space-y-1">
              {sessions.slice(0, 8).map((s) => (
                <li key={s.session_id}>
                  <button
                    onClick={() => onSelectSession(s.session_id)}
                    className={clsx(
                      'w-full text-left p-2 rounded-lg text-xs transition-colors flex items-start gap-2',
                      s.session_id === currentSessionId
                        ? 'bg-blue-950 text-blue-300'
                        : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200'
                    )}
                  >
                    <MessageSquare className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
                    <span className="truncate">{s.last_message}</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-3 border-t border-gray-800">
        <p className="text-xs text-gray-600 text-center">Powered by Gemini 2.5 Flash + RAG</p>
      </div>
    </aside>
  )
}
