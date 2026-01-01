'use client'

import { useState, useCallback } from 'react'
import type { Container } from '@/lib/types'
import { getContainers, selectContainer, getCurrentContainer, clearCurrentContainer } from '@/lib/api'

export function useContainers() {
  const [containers, setContainers] = useState<Container[]>([])
  const [currentContainer, setCurrentContainer] = useState<Container | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchContainers = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await getContainers()
      setContainers(data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to fetch containers')
    } finally {
      setLoading(false)
    }
  }, [])

  const fetchCurrentContainer = useCallback(async () => {
    try {
      const container = await getCurrentContainer()
      setCurrentContainer(container)
      return container
    } catch {
      setCurrentContainer(null)
      return null
    }
  }, [])

  const select = useCallback(async (containerId: string) => {
    setLoading(true)
    setError(null)
    try {
      const container = await selectContainer(containerId)
      setCurrentContainer(container)
      return container
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to select container')
      return null
    } finally {
      setLoading(false)
    }
  }, [])

  const clear = useCallback(async () => {
    await clearCurrentContainer()
    setCurrentContainer(null)
  }, [])

  return {
    containers,
    currentContainer,
    loading,
    error,
    fetchContainers,
    fetchCurrentContainer,
    select,
    clear,
  }
}
