'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import ContainerList from '@/components/containers/ContainerList'

interface Container {
  id: string
  name: string
  image: string
  status: string
  created?: string
}

export default function Home() {
  const [containers, setContainers] = useState<Container[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const router = useRouter()

  const fetchContainers = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch('/api/containers')
      if (!res.ok) throw new Error('Failed to fetch containers')
      const data = await res.json()
      setContainers(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchContainers()
  }, [])

  const handleSelect = async (containerId: string) => {
    try {
      const res = await fetch('/api/select-container', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ container_id: containerId }),
      })
      if (!res.ok) throw new Error('Failed to select container')
      router.push('/dashboard')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-8">
      {/* Header */}
      <div className="text-center mb-12">
        <h1 className="text-5xl font-bold mb-4">
          <span className="neon-text-cyan">TODOO</span>
        </h1>
        <p className="text-xl text-gray-400">
          Odoo Test Runner <span className="text-neon-magenta">v2</span>
        </p>
      </div>

      {/* Container selection */}
      <div className="w-full max-w-4xl">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-semibold text-white">
            Select a Container
          </h2>
          <button
            onClick={fetchContainers}
            disabled={loading}
            className="px-4 py-2 bg-surface-light hover:bg-surface-lighter rounded-lg
                       border border-neon-cyan/30 text-neon-cyan transition-all
                       hover:shadow-neon-cyan disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Loading...' : 'Refresh'}
          </button>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-neon-red/10 border border-neon-red/30 rounded-lg text-neon-red">
            {error}
          </div>
        )}

        <ContainerList
          containers={containers}
          loading={loading}
          onSelect={handleSelect}
        />
      </div>

      {/* Footer */}
      <div className="mt-12 text-gray-500 text-sm">
        <span className="text-neon-violet">Neon Glow</span> theme powered by Next.js + Tailwind
      </div>
    </div>
  )
}
