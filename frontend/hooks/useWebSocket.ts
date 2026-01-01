'use client'

import { useState, useRef, useCallback } from 'react'
import type { TestParams, WSMessage } from '@/lib/types'
import { getWebSocketUrl } from '@/lib/api'

type ConnectionStatus = 'disconnected' | 'connecting' | 'connected' | 'error'

export function useWebSocket() {
  const [status, setStatus] = useState<ConnectionStatus>('disconnected')
  const [messages, setMessages] = useState<WSMessage[]>([])
  const wsRef = useRef<WebSocket | null>(null)

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return
    }

    setStatus('connecting')
    setMessages([])

    const ws = new WebSocket(getWebSocketUrl())
    wsRef.current = ws

    ws.onopen = () => {
      setStatus('connected')
    }

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data) as WSMessage
        setMessages(prev => [...prev, msg])
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }

    ws.onclose = () => {
      setStatus('disconnected')
      wsRef.current = null
    }

    ws.onerror = () => {
      setStatus('error')
    }
  }, [])

  const send = useCallback((params: TestParams) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(params))
    } else {
      console.error('WebSocket not connected')
    }
  }, [])

  const disconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    setStatus('disconnected')
  }, [])

  const clearMessages = useCallback(() => {
    setMessages([])
  }, [])

  return {
    status,
    messages,
    connect,
    send,
    disconnect,
    clearMessages,
    isConnected: status === 'connected',
  }
}
