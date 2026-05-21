"""Tests for AgentExecutor — regression tests for Bounty #185."""

import asyncio
import pytest
from src.agent.executor import AgentExecutor


class TestExecutorCancelResult:
    """Regression tests: cancelled executions must store a clear terminal result."""

    @pytest.fixture
    def executor(self):
        return AgentExecutor(max_concurrent=2)

    async def _poll_result(self, executor, exec_id, timeout=6.0):
        """Poll get_result() until non-None or timeout."""
        deadline = asyncio.get_event_loop().time() + timeout
        while asyncio.get_event_loop().time() < deadline:
            r = executor.get_result(exec_id)
            if r is not None:
                return r
            await asyncio.sleep(0.05)
        return executor.get_result(exec_id)

    @pytest.mark.asyncio
    async def test_cancelled_execution_stores_cancelled_result(self, executor):
        """Cancelled tasks must store {status: 'cancelled'} so polling clients don't wait forever.
        
        Key insight: execute() is called in a background task so cancel() can fire
        before execute() returns. The task is registered in _active_tasks immediately
        after asyncio.create_task(), so cancel() finds it and fires reliably.
        """
        barrier = asyncio.Event()

        async def slow_task(agent_id, task):
            """10-second sleep — slow enough to cancel reliably."""
            try:
                await asyncio.sleep(10)
            except asyncio.CancelledError:
                raise  # propagate
            barrier.set()
            return "done"

        # Run execute() in a background task so we get control back immediately.
        # This mirrors how a real caller would cancel a task before execute() returns.
        bg = asyncio.create_task(executor.execute("agent-1", {"id": "task-1"}, slow_task))

        # Wait a moment for the task to start and register in _active_tasks
        await asyncio.sleep(0.1)
        assert list(executor._active_tasks.keys()), "Task should be in _active_tasks"

        exec_id = list(executor._active_tasks.keys())[0]

        cancelled = executor.cancel(exec_id)
        assert cancelled is True, "cancel() should return True for an active task"

        # Wait for cancellation to propagate and store the result
        result = await self._poll_result(executor, exec_id)

        assert result is not None, "Cancelled execution must store a result"
        assert result.get("status") == "cancelled", f"Expected status=cancelled, got: {result}"
        assert result.get("result") is None
        assert "error" not in result

    @pytest.mark.asyncio
    async def test_error_execution_stores_error(self, executor):
        """Non-cancellation errors are stored with the error message."""
        async def failing_task(agent_id, task):
            raise ValueError("boom")

        exec_id = await executor.execute("agent-1", {"id": "task-3"}, failing_task)
        await asyncio.sleep(0.05)

        result = executor.get_result(exec_id)
        assert result is not None
        assert "error" in result
        assert result["error"] == "boom"

    @pytest.mark.asyncio
    async def test_get_result_none_for_unknown(self, executor):
        """Unknown IDs return None."""
        assert executor.get_result("never-existed") is None
