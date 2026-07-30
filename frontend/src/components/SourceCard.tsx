import React, { useState } from 'react'
import { FileText, ChevronDown, ChevronUp } from 'lucide-react'
import { Source } from '../types'

interface Props {
  sources: Source[]
}

export default function SourceCard({ sources }: Props) {
  const [expanded, setExpanded] = useState(false)

  if (!sources.length) return null

  return (
    <div className="mt-3 border border-gray-800 rounded-lg overflow-hidden">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-3 py-2 bg-gray-900 hover:bg-gray-800 transition-colors text-xs text-gray-400"
      >
        <span className="flex items-center gap-1.5">
          <FileText className="w-3.5 h-3.5 text-blue-400" />
          {sources.length} source{sources.length > 1 ? 's' : ''} cited
        </span>
        {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
      </button>

      {expanded && (
        <div className="divide-y divide-gray-800">
          {sources.map((src, i) => (
            <div key={i} className="p-3 bg-gray-950">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-medium text-blue-400 truncate max-w-[70%]">
                  {src.filename}
                </span>
                <div className="flex items-center gap-2 text-xs text-gray-500">
                  <span>Page {src.page}</span>
                  <span className="bg-gray-800 px-1.5 py-0.5 rounded">
                    {(src.score * 100).toFixed(0)}% match
                  </span>
                </div>
              </div>
              <p className="text-xs text-gray-400 line-clamp-3 leading-relaxed">{src.text}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
