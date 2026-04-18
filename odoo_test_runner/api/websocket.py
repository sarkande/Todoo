"""WebSocket handlers for real-time test execution."""
import uuid
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect

from ..core.models import TestParams, TestRun, TestStatus
from ..services.docker import run_tests_stream, ensure_debugpy_installed, kill_existing_debugpy
from ..services.coverage import ensure_coverage_installed
from ..services.log_parser import LogParser, extract_summary
from .state import state


async def websocket_run_tests(websocket: WebSocket):
    """WebSocket endpoint for running tests with real-time log streaming."""
    await websocket.accept()

    try:
        # Receive test parameters
        data = await websocket.receive_json()
        params = TestParams(**data)

        if not state.current_container:
            await websocket.send_json({
                "type": "error",
                "message": "No container selected"
            })
            await websocket.close()
            return

        # Ensure debugpy is installed and port is free
        if params.debug:
            await websocket.send_json({
                "type": "log",
                "line": "[Preparing debug mode...]"
            })
            try:
                ensure_debugpy_installed(state.current_container.name)
                kill_existing_debugpy(state.current_container.name)
            except Exception:
                await websocket.send_json({
                    "type": "error",
                    "message": "Failed to prepare debugpy in container"
                })
                await websocket.close()
                return

        # Ensure coverage is installed if needed
        if params.with_coverage:
            await websocket.send_json({
                "type": "log",
                "line": "[Installing coverage if needed...]"
            })
            try:
                ensure_coverage_installed(state.current_container.name)
            except Exception:
                await websocket.send_json({
                    "type": "error",
                    "message": "Failed to install coverage in container"
                })
                await websocket.close()
                return

        # Create new test run
        run_id = str(uuid.uuid4())[:8]
        state.current_run = TestRun(
            id=run_id,
            container=state.current_container.name,
            test_tags=params.test_tags,
            started_at=datetime.now(),
            status=TestStatus.RUNNING
        )

        await websocket.send_json({
            "type": "start",
            "run_id": run_id,
            "container": state.current_container.name,
            "test_tags": params.test_tags
        })

        # Run tests and stream logs
        parser = LogParser()
        async for line in run_tests_stream(state.current_container.name, params):
            if line == "__DEBUGPY_READY__":
                await websocket.send_json({
                    "type": "debug_ready",
                    "port": params.debug_port
                })
                continue

            state.current_run.raw_logs.append(line)

            # Parse the line
            result = parser.parse_line(line)
            if result:
                state.current_run.results.append(result)
                await websocket.send_json({
                    "type": "test_result",
                    "result": result.model_dump()
                })

            # Send log line
            await websocket.send_json({
                "type": "log",
                "line": line
            })

        # Finalize parsing
        final_results = parser.finalize()
        for result in final_results:
            if result not in state.current_run.results:
                state.current_run.results.append(result)
                await websocket.send_json({
                    "type": "test_result",
                    "result": result.model_dump()
                })

        # Determine overall status
        state.current_run.finished_at = datetime.now()
        if any(r.status in (TestStatus.FAILED, TestStatus.ERROR) for r in state.current_run.results):
            state.current_run.status = TestStatus.FAILED
        else:
            state.current_run.status = TestStatus.PASSED

        # Send completion
        summary = extract_summary(state.current_run.results)
        await websocket.send_json({
            "type": "complete",
            "status": state.current_run.status.value,
            "summary": summary
        })

        # Save to history
        state.runs_history.append(state.current_run)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
    finally:
        if state.current_run and state.current_run.status == TestStatus.RUNNING:
            state.current_run.status = TestStatus.ERROR
            state.current_run.finished_at = datetime.now()
