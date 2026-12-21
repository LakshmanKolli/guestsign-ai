"""
GuestSign AI - question limits (Step 8)

Why: every guest question costs real money (your API credit). Without limits, one stranger
or one buggy script could ask thousands of questions and use it all up.

Two limits:
1. Per person: at most N questions per minute (stops spam).
2. For everyone together: at most M questions per day (a hard ceiling on your daily cost).

Both are kept in memory. That is fine for a demo. They reset if the server restarts, so
ALSO set a monthly spending limit in the Anthropic Console (the real safety net).
"""

import threading
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, max_requests, window_seconds):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.hits = defaultdict(deque)  # key -> times of recent requests
        self.lock = threading.Lock()    # the web server handles several requests at once

    def allow(self, key, now=None):
        """Return (allowed, seconds_to_wait). Records the request only if allowed."""
        now = time.time() if now is None else now
        with self.lock:
            recent = self.hits[key]
            while recent and now - recent[0] >= self.window_seconds:
                recent.popleft()
            if len(recent) >= self.max_requests:
                wait = int(self.window_seconds - (now - recent[0])) + 1
                return False, wait
            recent.append(now)
            return True, 0
