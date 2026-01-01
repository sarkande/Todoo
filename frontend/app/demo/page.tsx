'use client'

import StatsPanel from '@/components/stats/StatsPanel'

export default function DemoPage() {
  return (
    <div className="min-h-screen bg-surface p-6">
      <h1 className="text-3xl font-bold neon-text-cyan mb-6">Stats Demo</h1>
      <div className="h-[800px]">
        <StatsPanel stats={[]} />
      </div>
    </div>
  )
}
