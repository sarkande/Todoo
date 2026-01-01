# Séquence: Exécution de test

## Flux complet

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant F as Frontend
    participant WS as WebSocket
    participant APP as AppState
    participant DS as DockerService
    participant O as Odoo Container
    participant LP as LogParser

    %% Configuration
    U->>F: Configure test<br/>(tags, database, coverage)
    U->>F: Click "Run Tests"

    %% WebSocket connection
    F->>WS: Connect ws://host/ws/run-tests
    WS-->>F: Connection accepted

    %% Send params
    F->>WS: JSON {test_tags, db_name, with_coverage, ...}

    %% Coverage check
    alt with_coverage = true
        WS->>DS: ensure_coverage_installed(container)
        DS->>O: which python3-coverage
        alt Not installed
            DS->>O: apt-get install python3-coverage
            O-->>DS: Installed
        end
        DS-->>WS: Ready
        WS-->>F: {type: "log", line: "[Installing coverage...]"}
    end

    %% Create test run
    WS->>APP: Create TestRun(id, container, tags)
    WS-->>F: {type: "start", run_id, container, test_tags}
    F-->>U: Show "Running..."

    %% Execute tests
    WS->>DS: run_tests_stream(container, params)
    DS->>O: docker exec odoo --test-tags ...

    %% Streaming loop
    loop For each log line
        O-->>DS: stdout line
        DS-->>WS: yield line

        WS->>LP: parse_line(line)

        alt Test detected
            LP-->>WS: TestInfo updated
        end

        alt Test complete (FAIL/ERROR or next test)
            LP-->>WS: TestResult
            WS->>APP: results.append(result)
            WS-->>F: {type: "test_result", result}
            F-->>U: Add test to list
        end

        WS-->>F: {type: "log", line}
        F-->>U: Append to console
    end

    %% Finalization
    O-->>DS: Process exit (code 0 or 1)
    DS-->>WS: Stream ended

    WS->>LP: finalize()
    LP-->>WS: [remaining TestResults]

    loop For each remaining result
        WS->>APP: results.append(result)
        WS-->>F: {type: "test_result", result}
    end

    %% Calculate summary
    WS->>WS: Calculate summary<br/>(passed, failed, errors)
    WS->>APP: Update status (PASSED/FAILED)

    WS-->>F: {type: "complete", status, summary}
    F-->>U: Show final results

    %% Close
    WS->>WS: Close connection
```

---

## Détail: Phase de parsing

```mermaid
sequenceDiagram
    participant WS as WebSocket
    participant LP as LogParser
    participant TI as TestInfo

    Note over LP: Idle state

    WS->>LP: parse_line("Starting TestClass.method ...")
    LP->>TI: Create TestInfo
    LP-->>WS: None (no result yet)

    Note over LP: Test running

    WS->>LP: parse_line("... log line ...")
    LP->>TI: Append to log_lines
    LP-->>WS: None

    WS->>LP: parse_line("ERROR: TestClass.method")
    LP->>TI: status = ERROR
    LP-->>WS: None

    WS->>LP: parse_line("Traceback (most recent...")
    LP->>TI: in_traceback = true
    LP-->>WS: None

    WS->>LP: parse_line("psycopg2.errors.X: message")
    LP->>TI: error_message = "X: message"
    LP->>TI: in_traceback = false
    LP-->>WS: None

    Note over LP: Next test starts

    WS->>LP: parse_line("Starting OtherTest.other ...")
    LP->>TI: Create new TestInfo
    Note over LP: Previous test still pending

    WS->>LP: finalize()
    LP-->>WS: [TestResult, TestResult, ...]
```

---

## Détail: Gestion couverture

```mermaid
sequenceDiagram
    participant WS as WebSocket
    participant DS as DockerService
    participant O as Container

    WS->>DS: run_tests_stream(params.with_coverage=true)

    DS->>DS: Extract module from test_tags<br/>(/CMSark → CMSark)

    DS->>DS: Build coverage command
    Note right of DS: python3-coverage run<br/>--source=/mnt/extra-addons/CMSark<br/>--omit=*/tests/*<br/>/usr/bin/odoo --test-tags...

    DS->>O: docker exec [coverage_cmd]

    loop Streaming
        O-->>DS: Log line
        DS-->>WS: yield line
    end

    O-->>DS: Exit

    Note over WS: After tests complete

    WS->>DS: get_coverage_report(container)
    DS->>O: python3-coverage report --show-missing
    O-->>DS: Coverage output
    DS->>DS: Parse coverage output (regex)
    DS-->>WS: CoverageResult
```

## Voir aussi

- [[architecture-overview|Architecture globale]]
- [[sequence-websocket|Séquence WebSocket]]
- [[flowchart-log-parser|Flowchart Log Parser]]
