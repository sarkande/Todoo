'use client'

import { useMemo } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
  ScatterChart, Scatter, ZAxis
} from 'recharts'

interface TestStats {
  test_class: string
  test_method: string
  duration_ms: number
  queries: number
  status: 'passed' | 'failed' | 'error'
}

interface StatsPanelProps {
  stats: TestStats[]
}

// Mock data for development
const MOCK_STATS: TestStats[] = [
  { test_class: 'TestSaleOrder', test_method: 'test_create_order', duration_ms: 2450, queries: 127, status: 'passed' },
  { test_class: 'TestSaleOrder', test_method: 'test_confirm_order', duration_ms: 1890, queries: 98, status: 'passed' },
  { test_class: 'TestSaleOrder', test_method: 'test_cancel_order', duration_ms: 890, queries: 45, status: 'passed' },
  { test_class: 'TestInvoice', test_method: 'test_create_invoice', duration_ms: 3200, queries: 156, status: 'failed' },
  { test_class: 'TestInvoice', test_method: 'test_validate_invoice', duration_ms: 1200, queries: 67, status: 'passed' },
  { test_class: 'TestStock', test_method: 'test_move_stock', duration_ms: 4500, queries: 234, status: 'passed' },
  { test_class: 'TestStock', test_method: 'test_inventory', duration_ms: 1650, queries: 89, status: 'error' },
  { test_class: 'TestPurchase', test_method: 'test_create_po', duration_ms: 2100, queries: 112, status: 'passed' },
  { test_class: 'TestPurchase', test_method: 'test_receive_products', duration_ms: 2800, queries: 145, status: 'passed' },
  { test_class: 'TestPartner', test_method: 'test_create_partner', duration_ms: 450, queries: 23, status: 'passed' },
]

const STATUS_COLORS = {
  passed: '#00ff88',
  failed: '#ff0055',
  error: '#ff8800'
}

function CustomTooltip({ active, payload }: any) {
  if (!active || !payload?.length) return null
  const data = payload[0].payload
  return (
    <div className="bg-surface-dark border border-surface-light rounded px-3 py-2 text-sm">
      <p className="text-white font-medium">{data.name || data.test_method}</p>
      {data.duration_ms !== undefined && (
        <p className="text-gray-400">Temps: <span className="text-neon-cyan">{(data.duration_ms / 1000).toFixed(2)}s</span></p>
      )}
      {data.queries !== undefined && (
        <p className="text-gray-400">Queries: <span className="text-neon-magenta">{data.queries}</span></p>
      )}
    </div>
  )
}

export default function StatsPanel({ stats }: StatsPanelProps) {
  // Use mock data if no stats provided
  const data = stats.length > 0 ? stats : MOCK_STATS

  // Top 10 slowest tests
  const slowestTests = useMemo(() => {
    return [...data]
      .sort((a, b) => b.duration_ms - a.duration_ms)
      .slice(0, 10)
      .map(t => ({
        name: `${t.test_class.replace('Test', '')}.${t.test_method.replace('test_', '')}`,
        duration_ms: t.duration_ms,
        status: t.status
      }))
  }, [data])

  // Top 10 most queries
  const mostQueries = useMemo(() => {
    return [...data]
      .sort((a, b) => b.queries - a.queries)
      .slice(0, 10)
      .map(t => ({
        name: `${t.test_class.replace('Test', '')}.${t.test_method.replace('test_', '')}`,
        queries: t.queries,
        status: t.status
      }))
  }, [data])

  // Correlation data (time vs queries)
  const correlationData = useMemo(() => {
    return data.map(t => ({
      test_method: t.test_method,
      duration_ms: t.duration_ms,
      queries: t.queries,
      status: t.status,
      // Size based on queries for bubble effect
      z: Math.sqrt(t.queries) * 3
    }))
  }, [data])

  // Summary stats
  const summary = useMemo(() => {
    const totalTime = data.reduce((acc, t) => acc + t.duration_ms, 0)
    const totalQueries = data.reduce((acc, t) => acc + t.queries, 0)
    const avgTime = totalTime / data.length
    const avgQueries = totalQueries / data.length
    return { totalTime, totalQueries, avgTime, avgQueries }
  }, [data])

  return (
    <div className="h-full overflow-auto bg-surface rounded-xl border border-surface-light">
      {/* Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 p-4 border-b border-surface-light">
        <div className="bg-surface-dark rounded-lg p-3 text-center">
          <div className="text-2xl font-bold text-neon-cyan">{(summary.totalTime / 1000).toFixed(1)}s</div>
          <div className="text-xs text-gray-500">Temps total</div>
        </div>
        <div className="bg-surface-dark rounded-lg p-3 text-center">
          <div className="text-2xl font-bold text-neon-magenta">{summary.totalQueries}</div>
          <div className="text-xs text-gray-500">Total queries</div>
        </div>
        <div className="bg-surface-dark rounded-lg p-3 text-center">
          <div className="text-2xl font-bold text-neon-green">{(summary.avgTime / 1000).toFixed(2)}s</div>
          <div className="text-xs text-gray-500">Moy. temps/test</div>
        </div>
        <div className="bg-surface-dark rounded-lg p-3 text-center">
          <div className="text-2xl font-bold text-neon-violet">{Math.round(summary.avgQueries)}</div>
          <div className="text-xs text-gray-500">Moy. queries/test</div>
        </div>
      </div>

      <div className="p-4 space-y-6">
        {/* Slowest Tests Chart */}
        <div>
          <h3 className="text-sm font-semibold text-gray-400 mb-3 flex items-center gap-2">
            <span className="text-neon-cyan">⏱</span> Tests les plus lents
          </h3>
          <div className="h-64 bg-surface-dark rounded-lg p-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={slowestTests} layout="vertical" margin={{ left: 100, right: 20 }}>
                <XAxis
                  type="number"
                  tickFormatter={(v) => `${(v/1000).toFixed(1)}s`}
                  stroke="#666"
                  fontSize={11}
                />
                <YAxis
                  type="category"
                  dataKey="name"
                  stroke="#666"
                  fontSize={11}
                  width={100}
                />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="duration_ms" radius={[0, 4, 4, 0]}>
                  {slowestTests.map((entry, index) => (
                    <Cell key={index} fill={STATUS_COLORS[entry.status]} fillOpacity={0.8} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Most Queries Chart */}
        <div>
          <h3 className="text-sm font-semibold text-gray-400 mb-3 flex items-center gap-2">
            <span className="text-neon-magenta">🔍</span> Tests avec le plus de requêtes
          </h3>
          <div className="h-64 bg-surface-dark rounded-lg p-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={mostQueries} layout="vertical" margin={{ left: 100, right: 20 }}>
                <XAxis
                  type="number"
                  stroke="#666"
                  fontSize={11}
                />
                <YAxis
                  type="category"
                  dataKey="name"
                  stroke="#666"
                  fontSize={11}
                  width={100}
                />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="queries" radius={[0, 4, 4, 0]}>
                  {mostQueries.map((entry, index) => (
                    <Cell key={index} fill={STATUS_COLORS[entry.status]} fillOpacity={0.8} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Correlation Scatter Plot */}
        <div>
          <h3 className="text-sm font-semibold text-gray-400 mb-3 flex items-center gap-2">
            <span className="text-neon-violet">📊</span> Corrélation Temps / Queries
          </h3>
          <div className="h-64 bg-surface-dark rounded-lg p-2">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ left: 20, right: 20, bottom: 20 }}>
                <XAxis
                  type="number"
                  dataKey="duration_ms"
                  name="Temps"
                  tickFormatter={(v) => `${(v/1000).toFixed(1)}s`}
                  stroke="#666"
                  fontSize={11}
                  label={{ value: 'Temps (s)', position: 'bottom', fill: '#666', fontSize: 11 }}
                />
                <YAxis
                  type="number"
                  dataKey="queries"
                  name="Queries"
                  stroke="#666"
                  fontSize={11}
                  label={{ value: 'Queries', angle: -90, position: 'left', fill: '#666', fontSize: 11 }}
                />
                <ZAxis type="number" dataKey="z" range={[50, 400]} />
                <Tooltip content={<CustomTooltip />} />
                <Scatter data={correlationData}>
                  {correlationData.map((entry, index) => (
                    <Cell key={index} fill={STATUS_COLORS[entry.status]} fillOpacity={0.7} />
                  ))}
                </Scatter>
              </ScatterChart>
            </ResponsiveContainer>
          </div>
          <p className="text-xs text-gray-500 mt-2 text-center">
            Taille des points proportionnelle au nombre de queries
          </p>
        </div>
      </div>
    </div>
  )
}
