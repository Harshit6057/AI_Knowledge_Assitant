export interface Document {
  id: number
  filename: string
  file_size: number
  page_count: number
  chunk_count: number
  status: 'processing' | 'ready' | 'error'
  created_at: string
}

export interface Source {
  filename: string
  page: number
  text: string
  score: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  summary?: string
  sources?: Source[]
  confidence?: 'low' | 'medium' | 'high'
  confidence_score?: number
  timestamp: Date
  isLoading?: boolean
}

export interface ChatResponse {
  answer: string
  summary: string
  sources: Source[]
  confidence: 'low' | 'medium' | 'high'
  confidence_score: number
  session_id: string
}

export interface HistoryItem {
  id: number
  user_message: string
  assistant_message: string
  sources: Source[]
  confidence: string
  confidence_score: number
  created_at: string
}

export interface Session {
  session_id: string
  message_count: number
  last_message: string
  created_at: string
}
