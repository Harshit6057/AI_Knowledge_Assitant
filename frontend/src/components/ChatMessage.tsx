import React from 'react'
import { User, Brain } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { ChatMessage as ChatMessageType } from '../types'
import ConfidenceBadge from './ConfidenceBadge'
import SourceCard from './SourceCard'

interface Props {
  message: ChatMessageType
}

function TypingIndicator() {
  return (
    <div className="flex gap-1 items-center py-1">
      <span className="typing-dot" />
      <span className="typing-dot" />
      <span className="typing-dot" />
    </div>
  )
}

export default function ChatMessage({ message }: Props) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex gap-3 animate-slide-up ${isUser ? 'flex-row-reverse' : ''}`}>
      {/* Avatar */}
      <div
        className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
          isUser ? 'bg-blue-600' : 'bg-gray-700'
        }`}
      >
        {isUser ? <User className="w-4 h-4 text-white" /> : <Brain className="w-4 h-4 text-blue-400" />}
      </div>

      {/* Bubble */}
      <div className={`max-w-[75%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        {message.isLoading ? (
          <div className="card px-4 py-3">
            <TypingIndicator />
          </div>
        ) : (
          <>
            <div
              className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${
                isUser
                  ? 'bg-blue-600 text-white rounded-tr-sm'
                  : 'bg-gray-800 text-gray-100 rounded-tl-sm'
              }`}
            >
              {isUser ? (
                message.content
              ) : (
                <ReactMarkdown className="prose prose-invert prose-sm max-w-none">
                  {message.content}
                </ReactMarkdown>
              )}
            </div>

            {/* Assistant metadata */}
            {!isUser && !message.isLoading && (
              <div className="w-full">
                {message.confidence && (
                  <div className="mb-2">
                    <ConfidenceBadge level={message.confidence} score={message.confidence_score} />
                  </div>
                )}
                {message.summary && (
                  <p className="text-xs text-gray-500 italic mb-1">
                    Summary: {message.summary}
                  </p>
                )}
                {message.sources && message.sources.length > 0 && (
                  <SourceCard sources={message.sources} />
                )}
              </div>
            )}
          </>
        )}

        <span className="text-xs text-gray-600">
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    </div>
  )
}
