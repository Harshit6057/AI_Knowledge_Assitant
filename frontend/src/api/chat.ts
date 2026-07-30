import api from './client'
import { ChatResponse, HistoryItem, Session } from '../types'

export async function sendMessage(question: string, sessionId: string): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>('/chat', { question, session_id: sessionId })
  return data
}

export async function fetchHistory(sessionId: string): Promise<HistoryItem[]> {
  const { data } = await api.get<HistoryItem[]>(`/history?session_id=${sessionId}`)
  return data
}

export async function fetchSessions(): Promise<Session[]> {
  const { data } = await api.get<Session[]>('/sessions')
  return data
}
