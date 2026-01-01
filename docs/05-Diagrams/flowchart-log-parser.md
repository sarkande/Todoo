# Flowchart: Log Parser

## Algorithme principal

```mermaid
flowchart TD
    START([parse_line called]) --> EXTRACT_TS{Extract timestamp?}

    EXTRACT_TS -->|Yes| SAVE_TS[Save current_timestamp]
    EXTRACT_TS -->|No| EXTRACT_MOD
    SAVE_TS --> EXTRACT_MOD

    EXTRACT_MOD{Extract module?}
    EXTRACT_MOD -->|Yes| SAVE_MOD[Save current_module]
    EXTRACT_MOD -->|No| CHECK_START
    SAVE_MOD --> CHECK_START

    CHECK_START{Test start pattern?<br/>"Starting TestClass.method ..."}
    CHECK_START -->|Yes| HAS_CURRENT{current_test exists?}
    CHECK_START -->|No| CHECK_FAIL

    HAS_CURRENT -->|Yes| FINALIZE_PREV[Finalize previous test<br/>→ Return TestResult]
    HAS_CURRENT -->|No| CREATE_TEST
    FINALIZE_PREV --> CREATE_TEST[Create new TestInfo<br/>Set as current_test]
    CREATE_TEST --> RETURN_RESULT([Return TestResult or None])

    CHECK_FAIL{FAIL pattern?<br/>"FAIL: TestClass.method"}
    CHECK_FAIL -->|Yes| SET_FAILED[Set test status = FAILED<br/>Update current_test]
    CHECK_FAIL -->|No| CHECK_ERROR
    SET_FAILED --> RETURN_NONE

    CHECK_ERROR{ERROR pattern?<br/>"ERROR: TestClass.method"}
    CHECK_ERROR -->|Yes| SET_ERROR[Set test status = ERROR<br/>Update current_test]
    CHECK_ERROR -->|No| CHECK_TRACEBACK
    SET_ERROR --> RETURN_NONE

    CHECK_TRACEBACK{Traceback start?}
    CHECK_TRACEBACK -->|Yes| START_TB[Set in_traceback = true]
    CHECK_TRACEBACK -->|No| CHECK_PSYCOPG
    START_TB --> RETURN_NONE

    CHECK_PSYCOPG{psycopg2 error?}
    CHECK_PSYCOPG -->|Yes| CAPTURE_PSYCOPG[Capture error message<br/>Set in_traceback = false]
    CHECK_PSYCOPG -->|No| CHECK_ASSERT
    CAPTURE_PSYCOPG --> RETURN_NONE

    CHECK_ASSERT{AssertionError?}
    CHECK_ASSERT -->|Yes| CAPTURE_ASSERT[Capture assertion message<br/>Set in_traceback = false]
    CHECK_ASSERT -->|No| CHECK_OTHER_ERR
    CAPTURE_ASSERT --> RETURN_NONE

    CHECK_OTHER_ERR{Other error pattern?}
    CHECK_OTHER_ERR -->|Yes| CAPTURE_OTHER[Capture error message<br/>Set in_traceback = false]
    CHECK_OTHER_ERR -->|No| CHECK_SUMMARY
    CAPTURE_OTHER --> RETURN_NONE

    CHECK_SUMMARY{Summary line?<br/>"X failed, Y error(s) of Z"}
    CHECK_SUMMARY -->|Yes| SAVE_SUMMARY[Save summary stats]
    CHECK_SUMMARY -->|No| ADD_LOG
    SAVE_SUMMARY --> RETURN_NONE

    ADD_LOG[Add line to current_test.log_lines]
    ADD_LOG --> RETURN_NONE

    style START fill:#00f0ff,color:#000
    style RETURN_NONE fill:#666
    style SET_FAILED fill:#ff0055,color:#fff
    style SET_ERROR fill:#ff0055,color:#fff
    style CREATE_TEST fill:#00ff88,color:#000
```

---

## Pattern matching

```mermaid
flowchart LR
    subgraph "Regex Patterns"
        P1["timestamp<br/>^(\\d{4}-\\d{2}-\\d{2}...)"]
        P2["test_start<br/>Starting\\s+(\\w+)\\.(\\w+)"]
        P3["fail<br/>FAIL:\\s+(\\w+)\\.(\\w+)"]
        P4["error<br/>ERROR:\\s+(\\w+)\\.(\\w+)"]
        P5["traceback<br/>Traceback \\(most recent..."]
        P6["psycopg2<br/>psycopg2\\.errors\\.(\\w+)"]
        P7["assertion<br/>AssertionError:\\s*(.+)"]
        P8["other_error<br/>(?:[\\w.]+\\.)?(\\w+Error)"]
    end

    subgraph "Example Matches"
        E1["2024-01-15 10:00:00"]
        E2["Starting TestClass.test_method ..."]
        E3["FAIL: TestClass.test_method"]
        E4["ERROR: TestClass.test_method"]
        E5["Traceback (most recent call last):"]
        E6["psycopg2.errors.UndefinedTable: ..."]
        E7["AssertionError: Expected True"]
        E8["ValueError: invalid literal"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3
    P4 -.-> E4
    P5 -.-> E5
    P6 -.-> E6
    P7 -.-> E7
    P8 -.-> E8
```

---

## Machine à états

```mermaid
stateDiagram-v2
    [*] --> Idle: init()

    Idle --> TestRunning: "Starting TestClass.method ..."

    TestRunning --> TestRunning: Regular log line
    TestRunning --> InTraceback: "Traceback (most recent..."

    InTraceback --> InTraceback: Traceback line
    InTraceback --> ErrorCaptured: Error pattern matched

    TestRunning --> StatusMarked: "FAIL:" or "ERROR:"
    StatusMarked --> TestRunning: Continue parsing

    ErrorCaptured --> TestRunning: Next line

    TestRunning --> NextTest: "Starting OtherTest..."
    StatusMarked --> NextTest: "Starting OtherTest..."
    ErrorCaptured --> NextTest: "Starting OtherTest..."

    NextTest --> TestRunning: Create new TestInfo

    TestRunning --> Finalized: Summary line or finalize()
    StatusMarked --> Finalized: Summary line or finalize()
    ErrorCaptured --> Finalized: Summary line or finalize()

    Finalized --> [*]: Return results

    note right of Idle: Aucun test en cours
    note right of TestRunning: Test actif, collecte logs
    note right of InTraceback: Dans un traceback
    note right of ErrorCaptured: Erreur capturée
    note right of StatusMarked: FAIL/ERROR marqué
```

---

## Finalization

```mermaid
flowchart TD
    START([finalize called]) --> ITERATE{For each pending_test}

    ITERATE --> |Next test| CONVERT[Convert TestInfo to TestResult]
    CONVERT --> ADD[Add to results list]
    ADD --> ITERATE

    ITERATE --> |Done| RETURN([Return results list])

    style START fill:#00f0ff,color:#000
    style RETURN fill:#00ff88,color:#000
```

---

## Exemple de parsing

```mermaid
sequenceDiagram
    participant L as Log Lines
    participant P as Parser
    participant T as TestInfo

    Note over P: State: Idle

    L->>P: "2024-01-15 10:00:00 INFO Starting TestA.test_1 ..."
    P->>T: Create TestInfo(TestA, test_1)
    Note over P: State: TestRunning

    L->>P: "... some log output ..."
    P->>T: Append to log_lines

    L->>P: "ERROR: TestA.test_1"
    P->>T: status = ERROR
    Note over P: State: StatusMarked

    L->>P: "Traceback (most recent call last):"
    P->>T: in_traceback = true
    Note over P: State: InTraceback

    L->>P: "  File '/path/to/file.py', line 42"
    P->>T: Append to log_lines

    L->>P: "psycopg2.errors.UndefinedTable: relation 'foo' does not exist"
    P->>T: error_message = "UndefinedTable: relation 'foo'..."
    P->>T: in_traceback = false
    Note over P: State: ErrorCaptured

    L->>P: "2024-01-15 10:00:05 INFO Starting TestA.test_2 ..."
    P->>T: Create new TestInfo(TestA, test_2)
    Note over P: Previous test stays in pending_tests

    L->>P: finalize()
    P-->>P: Convert all pending to results
    Note over P: Returns [TestResult, TestResult]
```

## Voir aussi

- [[../02-Architecture/Backend-Structure|Structure Backend]]
- [[class-diagram-models|Diagramme de classes]]
- [[sequence-test-run|Séquence: Exécution de test]]
