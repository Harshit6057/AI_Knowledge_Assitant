import React, { useEffect, useRef, useState } from 'react'
import { Send, RotateCcw, Download } from 'lucide-react'
import { v4 as uuidv4 } from 'uuid'
import { ChatMessage as ChatMessageType } from '../types'
import { sendMessage } from '../api/chat'
import ChatMessage from './ChatMessage'
import SuggestedQuestions from './SuggestedQuestions'

interface Props {
  sessionId: string
  onSessionUpdate: () => void
  initialMessages?: ChatMessageType[]
}

export default function ChatWindow({ sessionId, onSessionUpdate, initialMessages = [] }: Props) {
  const [messages, setMessages] = useState<ChatMessageType[]>(initialMessages)
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  // Sync messages whenever sessionId OR initialMessages change
  useEffect(() => {
    setMessages(initialMessages)
    setInput('')
    setIsLoading(false)
  }, [sessionId, initialMessages]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async (question?: string) => {
    const q = (question ?? input).trim()
    if (!q || isLoading) return

    const userMsg: ChatMessageType = {
      id: uuidv4(),
      role: 'user',
      content: q,
      timestamp: new Date(),
    }
    const loadingMsg: ChatMessageType = {
      id: uuidv4(),
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      isLoading: true,
    }

    setMessages((prev) => [...prev, userMsg, loadingMsg])
    setInput('')
    setIsLoading(true)

    try {
      const response = await sendMessage(q, sessionId)
      const assistantMsg: ChatMessageType = {
        id: uuidv4(),
        role: 'assistant',
        content: response.answer,
        summary: response.summary,
        sources: response.sources,
        confidence: response.confidence,
        confidence_score: response.confidence_score,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev.slice(0, -1), assistantMsg])
      onSessionUpdate()
    } catch (err) {
      const errorMsg: ChatMessageType = {
        id: uuidv4(),
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
        confidence: 'low',
      }
      setMessages((prev) => [...prev.slice(0, -1), errorMsg])
    } finally {
      setIsLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleExport = () => {
    const text = messages
      .map((m) => `[${m.role.toUpperCase()}] ${m.timestamp.toISOString()}\n${m.content}`)
      .join('\n\n---\n\n')
    const blob = new Blob([text], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `chat-${sessionId.slice(0, 8)}.txt`
    a.click()
    URL.revokeObjectURL(url)
  }

  const isEmpty = messages.length === 0

  return (
    <div className="flex flex-col h-full">
      {/* Toolbar */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-800 bg-gray-900">
        <div>
          <h2 className="text-sm font-medium text-gray-200">Knowledge Assistant</h2>
          <p className="text-xs text-gray-500">Session: {sessionId.slice(0, 8)}…</p>
        </div>
        <div className="flex gap-2">
          {messages.length > 0 && (
            <button onClick={handleExport} className="btn-ghost text-xs flex items-center gap-1">
              <Download className="w-3.5 h-3.5" /> Export
            </button>
          )}
          <button
            onClick={() => setMessages([])}
            className="btn-ghost text-xs flex items-center gap-1"
            title="Clear chat"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Clear
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {isEmpty && (
          <div className="flex flex-col items-center justify-center h-full text-center py-12">
            <div className="w-16 h-16 bg-blue-600/20 rounded-2xl flex items-center justify-center mb-4">
              <span className="text-3xl">🧠</span>
            </div>
            <h3 className="text-lg font-semibold text-gray-300 mb-1">Ask anything about your documents</h3>
            <p className="text-sm text-gray-500 max-w-sm">
              Upload PDFs and ask questions. The AI will retrieve relevant context and generate grounded answers.
            </p>
          </div>
        )}
        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Suggested Questions */}
      {isEmpty && <SuggestedQuestions onSelect={(q) => handleSend(q)} />}

      {/* Input */}
      <div className="p-4 border-t border-gray-800 bg-gray-900">
        <div className="flex gap-3 items-end">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about your documents…"
            rows={1}
            className="input flex-1 resize-none min-h-[44px] max-h-32 py-2.5 text-sm"
            style={{ height: 'auto' }}
            disabled={isLoading}
          />
          <button
            onClick={() => handleSend()}
            disabled={!input.trim() || isLoading}
            className="btn-primary p-2.5 aspect-square flex items-center justify-center"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
        <p className="text-xs text-gray-600 mt-1.5 text-center">
          Shift+Enter for new line · Enter to send
        </p>
      </div>
    </div>
  )
}
