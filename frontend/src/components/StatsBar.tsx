import React from 'react'
import { FileText, Layers, MessageSquare, Activity } from 'lucide-react'
import { Document } from '../types'

interface Props {
  documents: Document[]
  messageCount: number
}

export default function StatsBar({ documents, messageCount }: Props) {
  const totalChunks = documents.reduce((s, d) => s + d.chunk_count, 0)
  const totalPages = documents.reduce((s, d) => s + d.page_count, 0)

  const stats = [
    { icon: FileText, label: 'Documents', value: documents.length, color: 'text-blue-400' },
    { icon: Layers, label: 'Pages Indexed', value: totalPages, color: 'text-purple-400' },
    { icon: Activity, label: 'Chunks', value: totalChunks, color: 'text-green-400' },
    { icon: MessageSquare, label: 'Messages', value: messageCount, color: 'text-yellow-400' },
  ]

  return (
    <div className="flex gap-4 px-4 py-2 border-b border-gray-800 bg-gray-950 overflow-x-auto">
      {stats.map((s) => (
        <div key={s.label} className="flex items-center gap-2 flex-shrink-0">
          <s.icon className={`w-4 h-4 ${s.color}`} />
          <div>
            <p className="text-sm font-semibold text-gray-200 leading-none">{s.value}</p>
            <p className="text-xs text-gray-600">{s.label}</p>
          </div>
        </div>
      ))}
    </div>
  )
}
