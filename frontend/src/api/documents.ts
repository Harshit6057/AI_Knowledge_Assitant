import api from './client'
import { Document } from '../types'

export async function fetchDocuments(): Promise<Document[]> {
  const { data } = await api.get<Document[]>('/documents')
  return data
}

export async function uploadDocument(file: File, onProgress?: (pct: number) => void): Promise<Document> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post('/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded * 100) / e.total))
      }
    },
  })
  return data
}

export async function deleteDocument(id: number): Promise<void> {
  await api.delete(`/document/${id}`)
}
