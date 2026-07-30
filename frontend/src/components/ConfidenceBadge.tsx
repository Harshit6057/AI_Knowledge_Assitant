import React from 'react'
import { clsx } from 'clsx'

interface Props {
  level: 'low' | 'medium' | 'high'
  score?: number
}

const config = {
  high: { label: 'High Confidence', cls: 'bg-green-900/60 text-green-400 border-green-800' },
  medium: { label: 'Medium Confidence', cls: 'bg-yellow-900/60 text-yellow-400 border-yellow-800' },
  low: { label: 'Low Confidence', cls: 'bg-red-900/60 text-red-400 border-red-800' },
}

export default function ConfidenceBadge({ level, score }: Props) {
  const { label, cls } = config[level] ?? config.low
  return (
    <span className={clsx('inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full border', cls)}>
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {label}
      {score !== undefined && <span className="opacity-70">({(score * 100).toFixed(0)}%)</span>}
    </span>
  )
}
