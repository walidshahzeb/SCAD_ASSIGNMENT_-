"""Load test for LibSeat booking endpoints.
Run one variant at a time:  locust -f locustfile.py V1Student   (or V2Student)
"""
import random

from locust import HttpUser, between, task


class _Student(HttpUser):
    abstract = True
    wait_time = between(0.5, 1.5)   # students re-click quickly at 8:00 am
    path = ""

    @task
    def book(self):
        seat = random.randint(1, 600)
        self.client.post(self.path, json={"student": self.environment.runner.user_count, "seat": seat},
                         name=self.path)


class V1Student(_Student):
    path = "/v1/bookings"


class V2Student(_Student):
    path = "/v2/bookings"
