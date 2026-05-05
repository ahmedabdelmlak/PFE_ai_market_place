import os
import time
import asyncio
import logging
from enum import Enum
from dataclasses import dataclass, field
from uuid import UUID, uuid4

logger = logging.getLogger("resource_manager")

MIN_RAM_GB = 4
QUEUE_TIMEOUT = 100  # seconds
CHECK_INTERVAL = 5    # seconds between RAM checks

class QueueStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    TIMEOUT = "timeout"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

@dataclass
class QueueItem:
    id: str
    model_name: str
    user_id: UUID
    model_id: UUID
    status: QueueStatus = QueueStatus.QUEUED
    created_at: float = field(default_factory=time.time)
    started_at: float | None = None
    container_id: str | None = None
    priority: int = 0  # higher = more priority

    def time_in_queue(self) -> float:
        return time.time() - self.created_at

    def is_timed_out(self) -> bool:
        return self.time_in_queue() > QUEUE_TIMEOUT


class ResourceManager:
    """Manages Docker resource allocation with FIFO queue."""

    def __init__(self):
        self._queue: list[QueueItem] = []
        self._running: dict[str, QueueItem] = {}  # container_id -> QueueItem
        self._history: list[QueueItem] = []
        self._monitor_task: asyncio.Task | None = None
        self._paused = False

    @property
    def queue_size(self) -> int:
        return len(self._queue)

    @property
    def running_count(self) -> int:
        return len(self._running)

    def get_available_ram_gb(self) -> float | None:
        """Return available RAM in GB or None if cannot determine."""
        try:
            meminfo = {}
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        key = parts[0].strip()
                        val = parts[1].strip().split()[0]
                        meminfo[key] = int(val)
            # MemAvailable is in kB
            available_kb = meminfo.get("MemAvailable", meminfo.get("MemFree", 0))
            return available_kb / (1024 * 1024)
        except Exception:
            return None

    def can_launch(self) -> bool:
        """Check if there are enough resources to launch a new container."""
        avail = self.get_available_ram_gb()
        if avail is None:
            return True  # cannot determine → allow (best effort)
        return avail >= MIN_RAM_GB

    def enqueue(self, model_name: str, user_id: UUID, model_id: UUID, priority: int = 0) -> QueueItem:
        """Add a model request to the queue."""
        item = QueueItem(
            id=uuid4().hex[:12],
            model_name=model_name,
            user_id=user_id,
            model_id=model_id,
            priority=priority,
        )
        self._queue.append(item)
        self._queue.sort(key=lambda x: (-x.priority, x.created_at))
        logger.info(f"[QUEUE] Added {item.id} for {model_name} (user={user_id}). Queue size: {len(self._queue)}")
        return item

    def dequeue(self) -> QueueItem | None:
        """Get the next item from the queue, or None if empty/cannot launch."""
        # Remove timed-out items first
        self._queue = [item for item in self._queue if not self._check_timeout(item)]

        if not self._queue:
            return None
        if not self.can_launch():
            return None
        item = self._queue.pop(0)
        item.status = QueueStatus.RUNNING
        item.started_at = time.time()
        logger.info(f"[DEQUEUE] Starting {item.id} for {item.model_name}. Running: {len(self._running)}, Queue: {len(self._queue)}")
        return item

    def mark_running(self, item: QueueItem, container_id: str):
        """Register a container as running."""
        item.container_id = container_id
        item.status = QueueStatus.RUNNING
        self._running[container_id] = item

    def mark_completed(self, container_id: str):
        """Mark a container as completed and remove from running."""
        item = self._running.pop(container_id, None)
        if item:
            item.status = QueueStatus.COMPLETED
            self._history.append(item)
            logger.info(f"[COMPLETED] {item.id} ({item.model_name}). Running: {len(self._running)}, Queue: {len(self._queue)}")
            return item
        return None

    def mark_rejected(self, item: QueueItem):
        """Mark a queued item as rejected."""
        if item in self._queue:
            self._queue.remove(item)
        item.status = QueueStatus.REJECTED
        self._history.append(item)

    def mark_timeout(self, item: QueueItem):
        """Mark a queued item as timed out."""
        if item in self._queue:
            self._queue.remove(item)
        item.status = QueueStatus.TIMEOUT
        self._history.append(item)
        logger.warning(f"[TIMEOUT] {item.id} ({item.model_name}) timed out after {item.time_in_queue():.0f}s")

    def _check_timeout(self, item: QueueItem) -> bool:
        """Check if an item has timed out. Returns True if it was removed."""
        if item.is_timed_out():
            item.status = QueueStatus.TIMEOUT
            self._history.append(item)
            logger.warning(f"[TIMEOUT] {item.id} ({item.model_name}) timed out after {item.time_in_queue():.0f}s")
            return True
        return False

    def clear_queue(self):
        """Cancel all queued items."""
        count = len(self._queue)
        for item in list(self._queue):
            item.status = QueueStatus.CANCELLED
            self._history.append(item)
        self._queue.clear()
        logger.info(f"[CLEAR_QUEUE] Cancelled {count} items")

    def kill_all(self) -> list[str]:
        """Return list of container IDs to kill."""
        return list(self._running.keys())

    def get_queue_status(self) -> dict:
        """Get current status for admin dashboard."""
        return {
            "queue_size": len(self._queue),
            "running": [
                {
                    "queue_id": item.id,
                    "model_name": item.model_name,
                    "container_id": item.container_id,
                    "started_at": item.started_at,
                    "time_in_queue": item.time_in_queue() if item.status == QueueStatus.QUEUED else 0,
                }
                for item in self._running.values()
            ],
            "queued": [
                {
                    "queue_id": item.id,
                    "model_name": item.model_name,
                    "time_in_queue": item.time_in_queue(),
                    "priority": item.priority,
                }
                for item in self._queue
            ],
            "available_ram_gb": self.get_available_ram_gb(),
            "can_launch": self.can_launch(),
            "recent_history": [
                {
                    "queue_id": item.id,
                    "model_name": item.model_name,
                    "status": item.status.value,
                }
                for item in self._history[-20:]
            ],
        }

    def get_user_item(self, queue_id: str) -> QueueItem | None:
        """Find an item by queue ID across running + queued."""
        for item in self._running.values():
            if item.id == queue_id:
                return item
        for item in self._queue:
            if item.id == queue_id:
                return item
        return None


# Singleton
resource_manager = ResourceManager()


async def start_queue_processor():
    """Background task that processes the queue."""
    logger.info("[QUEUE_PROCESSOR] Started")
    while True:
        try:
            # Check if we can launch from the queue
            # The actual launch happens when sandbox endpoints call dequeue()
            # This just logs and cleans up timeouts
            rm = resource_manager
            for item in list(rm._queue):
                if item.is_timed_out():
                    rm.mark_timeout(item)

            # Clean up completed containers from running dict
            for cid in list(rm._running.keys()):
                # Check if container still exists
                try:
                    proc = await asyncio.create_subprocess_shell(
                        f"docker inspect {cid} --format '{{{{.State.Running}}}}'",
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                    )
                    stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=5)
                    if b"false" in stdout.lower() or proc.returncode != 0:
                        rm.mark_completed(cid)
                except Exception:
                    pass

        except Exception as e:
            logger.error(f"[QUEUE_PROCESSOR] Error: {e}")

        await asyncio.sleep(CHECK_INTERVAL)
