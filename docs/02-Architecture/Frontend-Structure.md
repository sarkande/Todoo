# Structure du Frontend

## Frontend v1 (Vanilla)

Simple fichier HTML avec CSS et JS inline:

```
static/
└── index.html    # ~800 lignes, tout-en-un
```

### Limitations v1
- CSS non séparé, difficile à maintenir
- JS inline, pas de modules
- Pas de composants réutilisables
- Design basique

---

## Frontend v2 (Next.js)

### Stack technique

| Technologie | Usage |
|-------------|-------|
| **Next.js 14+** | Framework React avec App Router |
| **TypeScript** | Typage statique |
| **Tailwind CSS** | Utility-first CSS |
| **Custom Theme** | Neon Glow / Cyberpunk Neo-Y2K |

### Thème visuel: Neon Glow Cyberpunk

Palette de couleurs:
- **Primary**: Cyan électrique `#00f0ff`
- **Secondary**: Magenta néon `#ff00ff`
- **Accent**: Violet électrique `#8b00ff`
- **Success**: Vert néon `#00ff88`
- **Error**: Rouge néon `#ff0055`
- **Background**: Noir profond `#0a0a0f`
- **Surface**: Gris sombre `#1a1a2e`

Effets:
- Glow effects sur les éléments interactifs
- Gradients néon sur les bordures
- Animations subtiles de pulsation
- Typography moderne (Inter, JetBrains Mono)

### Structure des fichiers

```
frontend/
├── app/
│   ├── layout.tsx              # Layout principal + theme
│   ├── page.tsx                # Sélection container
│   ├── globals.css             # Styles globaux + animations
│   └── dashboard/
│       ├── layout.tsx          # Layout dashboard
│       └── page.tsx            # Interface principale
│
├── components/
│   ├── containers/
│   │   ├── ContainerList.tsx   # Liste des conteneurs
│   │   └── ContainerCard.tsx   # Carte conteneur
│   │
│   ├── tests/
│   │   ├── ModuleSelector.tsx  # Sélection module
│   │   ├── TestConfig.tsx      # Configuration test
│   │   ├── TestResults.tsx     # Liste résultats
│   │   └── TestItem.tsx        # Item de test
│   │
│   ├── coverage/
│   │   ├── CoveragePanel.tsx   # Panneau coverage
│   │   └── FileStats.tsx       # Stats par fichier
│   │
│   ├── logs/
│   │   ├── LogConsole.tsx      # Console logs
│   │   └── LogFilter.tsx       # Filtres regex
│   │
│   ├── stats/
│   │   └── StatsPanel.tsx      # Panel statistiques performance
│   │
│   └── ui/
│       ├── Button.tsx          # Bouton avec glow
│       ├── Card.tsx            # Carte avec bordure néon
│       ├── Badge.tsx           # Badge status
│       ├── Tabs.tsx            # Onglets
│       ├── Input.tsx           # Input avec glow focus
│       ├── Switch.tsx          # Toggle switch
│       └── Progress.tsx        # Barre de progression
│
├── hooks/
│   ├── useWebSocket.ts         # Connexion WebSocket
│   ├── useContainers.ts        # Gestion conteneurs
│   ├── useTestRun.ts           # Exécution tests
│   └── useCoverage.ts          # Données coverage
│
├── lib/
│   ├── api.ts                  # Client API REST
│   ├── types.ts                # Types TypeScript
│   └── utils.ts                # Utilitaires
│
├── styles/
│   └── theme.ts                # Configuration thème
│
├── tailwind.config.js          # Config Tailwind + couleurs
├── next.config.js              # Config Next.js
├── tsconfig.json               # Config TypeScript
└── package.json
```

### Composants clés

#### LogConsole.tsx
```tsx
// Console avec filtres, compteurs et recherche
interface LogConsoleProps {
  logs: string[];
  isRunning: boolean;
}

// Fonctionnalités:
// - Compteurs temps réel: warnings (⚠) et errors (✗)
// - Boutons filtres: afficher uniquement warnings ou erreurs
// - Filtre texte: recherche dans les logs
// - Auto-scroll intelligent (désactivable)
// - Mise en évidence visuelle (fond coloré pour erreurs/warnings)
```

#### TestResults.tsx
```tsx
// Liste des résultats avec logs expansibles
interface TestResult {
  module: string;
  test_class: string;
  test_method: string;
  status: 'passed' | 'failed' | 'error' | 'running';
  timestamp?: string;
  error_message?: string;
  log_lines?: string[];  // Logs associés au test
}

// Fonctionnalités:
// - Filtres cumulatifs par status (passed/failed/error)
// - Logs expansibles: cliquer sur un test pour voir ses logs
// - Indicateur ▶/▼ pour tests avec logs
// - Regroupement par module
// - Auto-scroll en mode running
```

#### CoveragePanel.tsx
```tsx
// Panneau coverage interactif avec vue source
interface CoveragePanelProps {
  coverage: CoverageData | null;
}

// Fonctionnalités:
// - Barre de progression globale
// - Liste des fichiers avec pourcentage
// - **Clic sur fichier → ouvre modal avec code source**
// - Lignes manquantes surlignées en rouge
// - Support notation plages (ex: "45-50, 120")
```

#### ModuleSelector.tsx
```tsx
// Sélection de modules avec cases à cocher
interface ModuleSelectorProps {
  onTagsChange: (tags: string) => void;
}

// Fonctionnalités:
// - Liste des modules détectés dans le conteneur
// - **Tous sélectionnés par défaut**
// - Génère automatiquement les tags (ex: "/Module1,/Module2")
// - Boutons "Tout sélectionner" / "Tout désélectionner"
```

#### TestConfig.tsx
```tsx
// Configuration des tests
// Fonctionnalités:
// - Test tags (input texte ou via ModuleSelector)
// - Database name (défaut: odoo)
// - **HTTP Port configurable** (défaut: 8070)
// - Coverage toggle
// - Bouton Run avec état disabled pendant exécution
```

#### StatsPanel.tsx
```tsx
// Panel de statistiques de performance avec graphiques Recharts
interface TestStats {
  test_class: string;
  test_method: string;
  duration_ms: number;
  queries: number;
  status: 'passed' | 'failed' | 'error';
}

// Fonctionnalités:
// - Résumé: temps total, queries total, moyennes
// - Bar chart horizontal: Top 10 tests les plus lents
// - Bar chart horizontal: Top 10 tests avec le plus de queries
// - Scatter plot: corrélation temps/queries
// - Couleurs par status (vert=passed, rouge=failed, orange=error)
// - Taille des points proportionnelle au nombre de queries
```

### Hooks personnalisés

#### useWebSocket.ts
```typescript
function useWebSocket(url: string) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [status, setStatus] = useState<'connecting' | 'connected' | 'disconnected'>();

  const send = (data: TestParams) => { ... };
  const disconnect = () => { ... };

  return { messages, status, send, disconnect };
}
```

### Layout Responsive

Le dashboard s'adapte à la taille de l'écran:

#### Grands écrans (≥1280px / xl)
```
┌──────────────────────────────────────────────────────┐
│ Header                                               │
├──────────┬───────────────────┬───────────────────────┤
│ Config   │ Console           │ Results               │
│          │                   │                       │
│ Module   │ Logs temps réel   │ Tests avec logs       │
│ Selector │ avec filtres      │ expansibles           │
│          │                   │                       │
│          │ ⚠ 5  ✗ 2         │ ✓ 10  ✗ 2  ⚠ 1       │
└──────────┴───────────────────┴───────────────────────┘
```

#### Petits écrans (<1280px)
```
┌────────────────────────────┐
│ Header                     │
├────────────────────────────┤
│ Config compact (input+btn) │
├────────────────────────────┤
│ [Console] [Results] [Cov.] │  ← Tabs
├────────────────────────────┤
│                            │
│    Contenu de l'onglet     │
│                            │
└────────────────────────────┘
```

### Tailles de police adaptatives (4K)

```css
/* Base */
html { font-size: 16px; }

/* Full HD+ */
@media (min-width: 1920px) {
  html { font-size: 18px; }
}

/* 4K */
@media (min-width: 2560px) {
  html { font-size: 20px; }
}
```

### Intégration Backend

En développement:
```bash
# Terminal 1 - Backend
todoo web --port 8000

# Terminal 2 - Frontend
cd frontend && npm run dev
# Proxy API vers localhost:8000
```

En production:
```bash
# Build static
cd frontend && npm run build && npm run export

# Copie vers backend
cp -r out/* ../odoo_test_runner/static-v2/

# Serveur unique
todoo-beta web
```

### Tailwind Config

```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      colors: {
        neon: {
          cyan: '#00f0ff',
          magenta: '#ff00ff',
          violet: '#8b00ff',
          green: '#00ff88',
          red: '#ff0055',
        },
        surface: {
          dark: '#0a0a0f',
          DEFAULT: '#1a1a2e',
          light: '#2a2a4e',
        }
      },
      boxShadow: {
        'neon-cyan': '0 0 20px rgba(0, 240, 255, 0.5)',
        'neon-magenta': '0 0 20px rgba(255, 0, 255, 0.5)',
        'neon-green': '0 0 20px rgba(0, 255, 136, 0.5)',
        'neon-red': '0 0 20px rgba(255, 0, 85, 0.5)',
      },
      animation: {
        'glow-pulse': 'glow-pulse 2s ease-in-out infinite',
      }
    }
  }
}
```

## Voir aussi

- [[../05-Diagrams/architecture-overview|Architecture globale]]
- [[Backend-Structure|Structure Backend]]
- [[API-Reference|Référence API]]
