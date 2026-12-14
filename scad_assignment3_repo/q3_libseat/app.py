"""LibSeat booking spike: v1 (confirm inside request) vs v2 (queue + worker)."""
import queue
import threading
import time

from fastapi import FastAPI

app = FastAPI(title="LibSeat spike")
CONFIRM_SECONDS = 0.3          # the slow confirmation step (~300 ms)
jobs = queue.Queue()
confirmed = []                 # processed bookings (in memory only)


def confirm(booking: dict) -> dict:
    time.sleep(CONFIRM_SECONDS)            # simulate slow confirmation
    return {"status": "confirmed", "seat": booking.get("seat")}


def worker() -> None:
    while True:
        booking = jobs.get()
        confirmed.append(confirm(booking))
        jobs.task_done()


threading.Thread(target=worker, daemon=True).start()


@app.post("/v1/bookings")
def book_v1(booking: dict):
    """Variant 1: confirmation runs INSIDE the request."""
    return confirm(booking)


@app.post("/v2/bookings")
def book_v2(booking: dict):
    """Variant 2: put on a queue, return immediately."""
    jobs.put(booking)
    return {"status": "received"}


@app.get("/stats")
def stats():
    return {"queued": jobs.qsize(), "confirmed": len(confirmed)}
