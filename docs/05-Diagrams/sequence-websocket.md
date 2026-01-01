# Séquence: WebSocket

## Protocole de communication

```mermaid
sequenceDiagram
    participant C as Client (Frontend)
    participant S as Server (FastAPI)

    Note over C,S: Connection Phase

    C->>S: WebSocket UPGRADE /ws/run-tests
    S-->>C: 101 Switching Protocols
    Note over C,S: Connection established

    Note over C,S: Configuration Phase

    C->>S: JSON Message
    Note right of C: {<br/>  "test_tags": "/Module",<br/>  "db_name": "odoo",<br/>  "with_coverage": true<br/>}

    S-->>C: Start Message
    Note left of S: {<br/>  "type": "start",<br/>  "run_id": "abc123",<br/>  "container": "...",<br/>  "test_tags": "/Module"<br/>}

    Note over C,S: Streaming Phase

    loop For each log line
        S-->>C: Log Message
        Note left of S: {<br/>  "type": "log",<br/>  "line": "2024-01-15..."<br/>}
    end

    loop For each test result
        S-->>C: Result Message
        Note left of S: {<br/>  "type": "test_result",<br/>  "result": {...}<br/>}
    end

    Note over C,S: Completion Phase

    S-->>C: Complete Message
    Note left of S: {<br/>  "type": "complete",<br/>  "status": "passed",<br/>  "summary": {...}<br/>}

    S->>C: Close Connection
```

---

## Messages détaillés

### Client → Serveur

```mermaid
graph LR
    subgraph "Client Message (unique)"
        A[TestParams]
    end

    A --> B["test_tags: string<br/>(required)"]
    A --> C["db_name: string<br/>(default: 'odoo')"]
    A --> D["db_host: string<br/>(default: 'db')"]
    A --> E["db_password: string<br/>(default: 'odoo')"]
    A --> F["http_port: int<br/>(default: 8070)"]
    A --> G["with_coverage: bool<br/>(default: false)"]
```

### Serveur → Client

```mermaid
graph TB
    subgraph "Message Types"
        START[type: start]
        LOG[type: log]
        RESULT[type: test_result]
        COMPLETE[type: complete]
        ERROR[type: error]
    end

    START --> S1[run_id: string]
    START --> S2[container: string]
    START --> S3[test_tags: string]

    LOG --> L1[line: string]

    RESULT --> R1[result: TestResult]
    R1 --> R2[module]
    R1 --> R3[test_class]
    R1 --> R4[test_method]
    R1 --> R5[status]
    R1 --> R6[error_message?]

    COMPLETE --> C1[status: passed/failed]
    COMPLETE --> C2[summary: object]
    C2 --> C3[total, passed, failed, errors]

    ERROR --> E1[message: string]

    style START fill:#00f0ff,color:#000
    style LOG fill:#666
    style RESULT fill:#00ff88,color:#000
    style COMPLETE fill:#8b00ff,color:#fff
    style ERROR fill:#ff0055,color:#fff
```

---

## Gestion des erreurs

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server

    alt No container selected
        C->>S: TestParams
        S-->>C: {type: "error", message: "No container selected"}
        S->>C: Close
    end

    alt Container not found
        C->>S: TestParams
        S-->>C: {type: "error", message: "Container not found"}
        S->>C: Close
    end

    alt Coverage install failed
        C->>S: TestParams (with_coverage: true)
        S-->>C: {type: "log", line: "[Installing coverage...]"}
        S-->>C: {type: "error", message: "Failed to install coverage"}
        S->>C: Close
    end

    alt Client disconnects
        C->>S: TestParams
        S-->>C: {type: "start", ...}
        Note over S: Running tests...
        C-xS: Disconnect
        Note over S: Cleanup, mark run as ERROR
    end

    alt Server exception
        C->>S: TestParams
        S-->>C: {type: "start", ...}
        Note over S: Exception occurs
        S-->>C: {type: "error", message: "..."}
        Note over S: Mark run as ERROR
    end
```

---

## Implémentation client (TypeScript)

```mermaid
stateDiagram-v2
    [*] --> Disconnected

    Disconnected --> Connecting: connect()
    Connecting --> Connected: onopen
    Connecting --> Disconnected: onerror

    Connected --> Running: send(params)
    Running --> Running: onmessage (log/result)
    Running --> Completed: onmessage (complete)
    Running --> Error: onmessage (error)

    Completed --> Disconnected: onclose
    Error --> Disconnected: onclose

    Connected --> Disconnected: disconnect()
    Running --> Disconnected: disconnect()
```

### Hook useWebSocket

```typescript
// Simplified implementation
function useWebSocket(url: string) {
  const [status, setStatus] = useState<Status>('disconnected');
  const [messages, setMessages] = useState<Message[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    setStatus('connecting');
    wsRef.current = new WebSocket(url);

    wsRef.current.onopen = () => setStatus('connected');
    wsRef.current.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      setMessages(prev => [...prev, msg]);
    };
    wsRef.current.onclose = () => setStatus('disconnected');
    wsRef.current.onerror = () => setStatus('disconnected');
  }, [url]);

  const send = useCallback((params: TestParams) => {
    wsRef.current?.send(JSON.stringify(params));
  }, []);

  return { status, messages, connect, send };
}
```

## Voir aussi

- [[sequence-test-run|Séquence: Exécution complète]]
- [[../02-Architecture/API-Reference|Référence API]]
