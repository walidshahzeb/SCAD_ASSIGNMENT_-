"""Run one variant at a time:  locust -f locustfile.py PollingUser   (or SSEUser)
Staleness = time between the server changing a status and this client seeing it."""
import random, time, json
from locust import HttpUser, constant, task, events


def report_staleness(name, seconds):
    events.request.fire(request_type="STALE", name=name, response_time=seconds * 1000,
                        response_length=0, exception=None, context={})


class PollingUser(HttpUser):
    wait_time = constant(2)                      # phone polls every 2 s

    def on_start(self):
        self.order, self.seen = random.randrange(50), None

    @task
    def poll(self):
        with self.client.get(f"/status/{self.order}", name="/status", catch_response=True) as r:
            d = r.json()
            if self.seen is not None and d["status"] != self.seen:      # a change just became visible
                report_staleness("polling staleness", time.time() - d["changed_at"])
            self.seen = d["status"]


class SSEUser(HttpUser):
    wait_time = constant(1)

    @task
    def listen(self):
        order, end, first = random.randrange(50), time.time() + 20, True
        with self.client.get(f"/stream/{order}", stream=True, name="/stream", catch_response=True) as r:
            for line in r.iter_lines():
                if line.startswith(b"data:"):
                    d = json.loads(line[5:])
                    if not first:                                       # skip the initial snapshot
                        report_staleness("sse staleness", time.time() - d["changed_at"])
                    first = False
                if time.time() > end:
                    break
