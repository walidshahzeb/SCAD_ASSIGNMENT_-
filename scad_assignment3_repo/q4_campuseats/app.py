"""CampusEats order-status spike: polling (/status) vs server-sent events (/stream)."""
import asyncio, json, random, time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

STATES = ["received", "cooking", "ready"]
orders = {i: {"state": 0, "changed_at": time.time()} for i in range(50)}   # 50 orders


async def simulator():
    """Every order moves to its next status after a random 2-6 s (ready -> received again)."""
    nxt = {i: time.time() + random.uniform(2, 6) for i in orders}
    while True:
        now = time.time()
        for i, o in orders.items():
            if now >= nxt[i]:
                o["state"] = (o["state"] + 1) % 3
                o["changed_at"] = now
                nxt[i] = now + random.uniform(2, 6)
        await asyncio.sleep(0.1)


@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(simulator())
    yield
    task.cancel()


app = FastAPI(lifespan=lifespan)


def snapshot(i):
    o = orders[i]
    return {"order": i, "status": STATES[o["state"]], "changed_at": o["changed_at"]}


@app.get("/status/{i}")                      # variant A: client polls this every 2 s
def status(i: int):
    return snapshot(i % 50)


@app.get("/stream/{i}")                      # variant B: server pushes every change
async def stream(i: int):
    i %= 50

    async def events():
        last = None
        while True:
            cur = orders[i]["changed_at"]
            if cur != last:
                last = cur
                yield f"data: {json.dumps(snapshot(i))}\n\n"
            await asyncio.sleep(0.1)

    return StreamingResponse(events(), media_type="text/event-stream")
