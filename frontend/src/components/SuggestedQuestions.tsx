import React from 'react'
import { Lightbulb } from 'lucide-react'

const SUGGESTIONS = [
  'What is the leave policy?',
  'How do I submit an insurance claim?',
  'What are the work from home guidelines?',
  'How do I onboard a new employee?',
  'What is the expense reimbursement process?',
  'Summarize the IT security policy',
]

interface Props {
  onSelect: (q: string) => void
}

export default function SuggestedQuestions({ onSelect }: Props) {
  return (
    <div className="px-4 py-3">
      <p className="text-xs text-gray-500 flex items-center gap-1 mb-2">
        <Lightbulb className="w-3.5 h-3.5 text-yellow-500" /> Suggested questions
      </p>
      <div className="flex flex-wrap gap-2">
        {SUGGESTIONS.map((q) => (
          <button
            key={q}
            onClick={() => onSelect(q)}
            className="text-xs bg-gray-800 hover:bg-gray-700 border border-gray-700 text-gray-300 px-3 py-1.5 rounded-full transition-colors"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  )
}
