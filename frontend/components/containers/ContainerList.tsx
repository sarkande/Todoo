interface Container {
  id: string
  name: string
  image: string
  status: string
  created?: string
}

interface ContainerListProps {
  containers: Container[]
  loading: boolean
  onSelect: (id: string) => void
}

export default function ContainerList({ containers, loading, onSelect }: ContainerListProps) {
  if (loading) {
    return (
      <div className="grid gap-4 md:grid-cols-2">
        {[1, 2, 3, 4].map((i) => (
          <div
            key={i}
            className="p-6 bg-surface rounded-xl border border-surface-light animate-pulse"
          >
            <div className="h-6 bg-surface-light rounded w-1/2 mb-4" />
            <div className="h-4 bg-surface-light rounded w-3/4 mb-2" />
            <div className="h-4 bg-surface-light rounded w-1/2" />
          </div>
        ))}
      </div>
    )
  }

  if (containers.length === 0) {
    return (
      <div className="text-center py-12 px-6 bg-surface rounded-xl border border-surface-light">
        <div className="text-6xl mb-4">🐳</div>
        <h3 className="text-xl font-semibold text-white mb-2">No containers running</h3>
        <p className="text-gray-400">
          Start a Docker container with Odoo to begin testing
        </p>
      </div>
    )
  }

  return (
    <div className="grid gap-4 md:grid-cols-2">
      {containers.map((container) => (
        <button
          key={container.id}
          onClick={() => onSelect(container.name)}
          className="group p-6 bg-surface rounded-xl border border-surface-light
                     hover:border-neon-cyan/50 transition-all duration-300
                     text-left card-hover neon-border"
        >
          {/* Status indicator */}
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-neon-green animate-pulse" />
              <span className="text-xs text-gray-400 uppercase tracking-wide">
                {container.status}
              </span>
            </div>
            <span className="text-xs text-gray-600 font-mono">
              {container.id.slice(0, 12)}
            </span>
          </div>

          {/* Container name */}
          <h3 className="text-xl font-semibold text-white group-hover:text-neon-cyan transition-colors mb-2">
            {container.name}
          </h3>

          {/* Image */}
          <div className="flex items-center gap-2 text-gray-400">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
            </svg>
            <span className="text-sm font-mono">{container.image}</span>
          </div>

          {/* Created at */}
          {container.created && (
            <div className="mt-2 text-xs text-gray-500">
              Created: {container.created}
            </div>
          )}

          {/* Hover arrow */}
          <div className="mt-4 flex justify-end">
            <span className="text-gray-600 group-hover:text-neon-cyan group-hover:translate-x-1 transition-all">
              →
            </span>
          </div>
        </button>
      ))}
    </div>
  )
}
