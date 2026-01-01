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
// Console avec filtres et recherche regex
interface LogConsoleProps {
  logs: string[];
  filter?: string;
  levels?: ('INFO' | 'WARNING' | 'ERROR')[];
}
```

#### TestResults.tsx
```tsx
// Liste des résultats avec status badges
interface TestResultsProps {
  results: TestResult[];
  onSelectTest?: (test: TestResult) => void;
}
```

#### CoveragePanel.tsx
```tsx
// Affichage conditionnel si coverage activé
interface CoveragePanelProps {
  coverage: CoverageReport | null;
  visible: boolean;
}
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
