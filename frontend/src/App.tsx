import React, { useState, useEffect, useCallback } from 'react'
import { v4 as uuidv4 } from 'uuid'
import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'
import UploadPanel from './components/UploadPanel'
import StatsBar from './components/StatsBar'
import { Document, ChatMessage, HistoryItem, Session } from './types'
import { fetchDocuments, deleteDocument } from './api/documents'
import { fetchHistory, fetchSessions } from './api/chat'

function historyToMessages(history: HistoryItem[]): ChatMessage[] {
  const msgs: ChatMessage[] = []
  for (const h of history) {
    msgs.push({
      id: `h-user-${h.id}`,
      role: 'user',
      content: h.user_message,
      timestamp: new Date(h.created_at),
    })
    msgs.push({
      id: `h-asst-${h.id}`,
      role: 'assistant',
      content: h.assistant_message,
      sources: h.sources,
      confidence: h.confidence as 'low' | 'medium' | 'high',
      confidence_score: h.confidence_score,
      timestamp: new Date(h.created_at),
    })
  }
  return msgs
}

export default function App() {
  const [documents, setDocuments] = useState<Document[]>([])
  const [sessions, setSessions] = useState<Session[]>([])
  const [currentSessionId, setCurrentSessionId] = useState<string>(() => uuidv4())
  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const [initialMessages, setInitialMessages] = useState<ChatMessage[]>([])
  const [totalMessages, setTotalMessages] = useState(0)

  const loadDocuments = useCallback(async () => {
    try {
      const docs = await fetchDocuments()
      setDocuments(docs)
    } catch (e) {
      console.error('Failed to load documents', e)
    }
  }, [])

  const loadSessions = useCallback(async () => {
    try {
      const s = await fetchSessions()
      setSessions(s)
      setTotalMessages(s.reduce((acc, sess) => acc + sess.message_count, 0))
    } catch (e) {
      console.error('Failed to load sessions', e)
    }
  }, [])

  useEffect(() => {
    loadDocuments()
    loadSessions()
  }, [loadDocuments, loadSessions])

  const handleNewChat = () => {
    setCurrentSessionId(uuidv4())
    setInitialMessages([])
  }

  const handleSelectSession = async (id: string) => {
    // Clear immediately so ChatWindow resets before history arrives
    setInitialMessages([])
    setCurrentSessionId(id)
    try {
      const history = await fetchHistory(id)
      setInitialMessages(historyToMessages(history))
    } catch (e) {
      console.error('Failed to load session history', e)
    }
  }

  const handleDeleteDocument = async (id: number) => {
    try {
      await deleteDocument(id)
      setDocuments((prev) => prev.filter((d) => d.id !== id))
    } catch (e) {
      console.error('Failed to delete document', e)
    }
  }

  const handleUploadSuccess = (doc: Document) => {
    setDocuments((prev) => [doc, ...prev])
  }

  return (
    <div className="flex h-screen bg-gray-950 overflow-hidden">
      <Sidebar
        documents={documents}
        sessions={sessions}
        currentSessionId={currentSessionId}
        onNewChat={handleNewChat}
        onSelectSession={handleSelectSession}
        onDeleteDocument={handleDeleteDocument}
        isUploadOpen={isUploadOpen}
        onToggleUpload={() => setIsUploadOpen(!isUploadOpen)}
      />

      {/* Main content */}
      <main className="flex-1 flex flex-col min-w-0">
        <StatsBar documents={documents} messageCount={totalMessages} />

        {isUploadOpen && (
          <UploadPanel onUploadSuccess={handleUploadSuccess} />
        )}

        <div className="flex-1 overflow-hidden">
          <ChatWindow
            sessionId={currentSessionId}
            onSessionUpdate={loadSessions}
            initialMessages={initialMessages}
          />
        </div>
      </main>
    </div>
  )
}
