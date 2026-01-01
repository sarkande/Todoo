'use client'

import { useState, useEffect } from 'react'

interface TestFile {
  name: string
  classes: string[]
}

interface Module {
  name: string
  path: string
  test_files: TestFile[]
  test_count: number
  class_count: number
}

interface ModuleSelectorProps {
  onTagsChange: (tags: string) => void
}

export default function ModuleSelector({ onTagsChange }: ModuleSelectorProps) {
  const [modules, setModules] = useState<Module[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [expanded, setExpanded] = useState<Set<string>>(new Set())
  const [selectedModules, setSelectedModules] = useState<Set<string>>(new Set())
  const [selectedFiles, setSelectedFiles] = useState<Map<string, Set<string>>>(new Map())

  useEffect(() => {
    loadModules()
  }, [])

  const loadModules = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch('/api/modules')
      if (!res.ok) throw new Error('Failed to load modules')
      const data = await res.json()
      const loadedModules: Module[] = data.modules || []
      setModules(loadedModules)

      // Select all modules by default
      if (loadedModules.length > 0) {
        const allSelected = new Set(loadedModules.map(m => m.name))
        const allFiles = new Map<string, Set<string>>()
        loadedModules.forEach(m => {
          allFiles.set(m.name, new Set(m.test_files.map(f => f.name)))
        })
        setSelectedModules(allSelected)
        setSelectedFiles(allFiles)

        // Generate tags for all modules
        const tags = loadedModules.map(m => `/${m.name}`)
        onTagsChange(tags.join(','))
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Unknown error')
    } finally {
      setLoading(false)
    }
  }

  const toggleExpand = (moduleName: string) => {
    const newExpanded = new Set(expanded)
    if (newExpanded.has(moduleName)) {
      newExpanded.delete(moduleName)
    } else {
      newExpanded.add(moduleName)
    }
    setExpanded(newExpanded)
  }

  const toggleModule = (moduleName: string) => {
    const newSelected = new Set(selectedModules)
    const newFiles = new Map(selectedFiles)

    if (newSelected.has(moduleName)) {
      newSelected.delete(moduleName)
      newFiles.delete(moduleName)
    } else {
      newSelected.add(moduleName)
      // Select all files
      const module = modules.find(m => m.name === moduleName)
      if (module) {
        newFiles.set(moduleName, new Set(module.test_files.map(f => f.name)))
      }
    }

    setSelectedModules(newSelected)
    setSelectedFiles(newFiles)
    updateTags(newSelected, newFiles)
  }

  const toggleFile = (moduleName: string, fileName: string) => {
    const newFiles = new Map(selectedFiles)
    const moduleFiles = newFiles.get(moduleName) || new Set()
    const newModuleFiles = new Set(moduleFiles)

    if (newModuleFiles.has(fileName)) {
      newModuleFiles.delete(fileName)
    } else {
      newModuleFiles.add(fileName)
    }

    if (newModuleFiles.size === 0) {
      newFiles.delete(moduleName)
    } else {
      newFiles.set(moduleName, newModuleFiles)
    }

    // Update module selection state
    const newSelected = new Set(selectedModules)
    const module = modules.find(m => m.name === moduleName)
    if (module && newModuleFiles.size === module.test_files.length) {
      newSelected.add(moduleName)
    } else {
      newSelected.delete(moduleName)
    }

    setSelectedModules(newSelected)
    setSelectedFiles(newFiles)
    updateTags(newSelected, newFiles)
  }

  const updateTags = (selected: Set<string>, files: Map<string, Set<string>>) => {
    const tags: string[] = []

    modules.forEach(module => {
      if (selected.has(module.name)) {
        // Full module selected
        tags.push(`/${module.name}`)
      } else {
        // Check for partial selection
        const moduleFiles = files.get(module.name)
        if (moduleFiles && moduleFiles.size > 0) {
          // Get classes for selected files
          module.test_files.forEach(file => {
            if (moduleFiles.has(file.name)) {
              file.classes.forEach(cls => {
                tags.push(`/${module.name}:${cls}`)
              })
            }
          })
        }
      }
    })

    onTagsChange(tags.join(','))
  }

  const selectAll = () => {
    const newSelected = new Set(modules.map(m => m.name))
    const newFiles = new Map<string, Set<string>>()
    modules.forEach(m => {
      newFiles.set(m.name, new Set(m.test_files.map(f => f.name)))
    })
    setSelectedModules(newSelected)
    setSelectedFiles(newFiles)
    updateTags(newSelected, newFiles)
  }

  const selectNone = () => {
    setSelectedModules(new Set())
    setSelectedFiles(new Map())
    onTagsChange('')
  }

  const getModuleState = (moduleName: string): 'none' | 'partial' | 'all' => {
    if (selectedModules.has(moduleName)) return 'all'
    const moduleFiles = selectedFiles.get(moduleName)
    if (moduleFiles && moduleFiles.size > 0) return 'partial'
    return 'none'
  }

  const selectedCount = Array.from(selectedFiles.values()).reduce((acc, set) => acc + set.size, 0)

  if (loading) {
    return (
      <div className="p-4 bg-surface rounded-xl border border-surface-light">
        <div className="text-gray-400 text-center py-4 animate-pulse">
          Scanning modules...
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-4 bg-surface rounded-xl border border-neon-red/30">
        <div className="text-neon-red text-center py-4">{error}</div>
        <button
          onClick={loadModules}
          className="w-full mt-2 px-3 py-2 bg-surface-light hover:bg-surface-lighter rounded text-sm"
        >
          Retry
        </button>
      </div>
    )
  }

  return (
    <div className="bg-surface rounded-xl border border-surface-light neon-border overflow-hidden">
      {/* Header */}
      <div className="p-3 border-b border-surface-light flex items-center justify-between">
        <h3 className="text-sm font-semibold text-white">Test Modules</h3>
        <div className="flex gap-1">
          <button
            onClick={selectAll}
            className="px-2 py-1 bg-surface-light hover:bg-surface-lighter rounded text-xs text-gray-300"
          >
            All
          </button>
          <button
            onClick={selectNone}
            className="px-2 py-1 bg-surface-light hover:bg-surface-lighter rounded text-xs text-gray-300"
          >
            None
          </button>
          <button
            onClick={loadModules}
            className="px-2 py-1 bg-neon-cyan/20 hover:bg-neon-cyan/30 text-neon-cyan rounded text-xs"
          >
            ↻
          </button>
        </div>
      </div>

      {/* Module list */}
      <div className="max-h-48 overflow-y-auto">
        {modules.length === 0 ? (
          <div className="text-gray-500 text-center py-6 text-sm">
            No test modules found
          </div>
        ) : (
          modules.map(module => {
            const state = getModuleState(module.name)
            const isExpanded = expanded.has(module.name)
            const moduleFiles = selectedFiles.get(module.name) || new Set()

            return (
              <div key={module.name} className="border-b border-surface-light/50 last:border-0">
                {/* Module row */}
                <div className="flex items-center gap-2 p-2 hover:bg-surface-light/30 transition-colors">
                  <button
                    onClick={() => toggleExpand(module.name)}
                    className="text-gray-400 text-xs w-4"
                  >
                    {isExpanded ? '▼' : '▶'}
                  </button>
                  <input
                    type="checkbox"
                    checked={state === 'all'}
                    ref={el => {
                      if (el) el.indeterminate = state === 'partial'
                    }}
                    onChange={() => toggleModule(module.name)}
                    className="w-4 h-4 rounded bg-surface-dark border-surface-light
                               text-neon-cyan focus:ring-neon-cyan/50"
                  />
                  <button
                    onClick={() => toggleExpand(module.name)}
                    className="flex-1 text-left"
                  >
                    <span className="text-sm text-white">{module.name}</span>
                    <span className="text-xs text-gray-500 ml-2">
                      ({module.class_count} classes)
                    </span>
                  </button>
                </div>

                {/* Files */}
                {isExpanded && (
                  <div className="pl-8 pb-2 pr-2 space-y-1">
                    {module.test_files.map(file => (
                      <div
                        key={file.name}
                        className="flex items-center gap-2 p-1.5 rounded hover:bg-surface-light/20 transition-colors"
                      >
                        <input
                          type="checkbox"
                          checked={moduleFiles.has(file.name)}
                          onChange={() => toggleFile(module.name, file.name)}
                          className="w-3 h-3 rounded bg-surface-dark border-surface-light
                                     text-neon-magenta focus:ring-neon-magenta/50"
                        />
                        <span className="text-xs text-gray-400 font-mono">
                          {file.name}
                        </span>
                        <span className="text-xs text-gray-600">
                          ({file.classes.length})
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )
          })
        )}
      </div>

      {/* Footer */}
      {selectedCount > 0 && (
        <div className="p-2 border-t border-surface-light bg-surface-dark/50 text-xs text-gray-400">
          Selected: <span className="text-neon-cyan font-semibold">{selectedCount}</span> files
        </div>
      )}
    </div>
  )
}
