# SCAD Assignment 03 – Spikes and Load Tests

Course: Software Construction and Development (BS-SE VI), COMSATS University Islamabad, Attock Campus.
AI tool used for code generation: **<write tool + version here>**

## Setup
```bash
pip install -r requirements.txt
```

## Q3 – LibSeat booking endpoint (/v1 in-request vs /v2 queued)
```bash
cd q3_libseat
uvicorn app:app --port 8000                      # terminal 1 (restart before every run)
locust -f locustfile.py V1Student --host http://localhost:8000   # terminal 2, open http://localhost:8089
locust -f locustfile.py V2Student --host http://localhost:8000
curl http://localhost:8000/stats                 # after a v2 run: queue backlog
```
Test settings: users 100 then 200, spawn rate 20/s, run time 60 s, wait_time between(0.5, 1.5). Only the user count changes between runs.

## Q4 – CampusEats order status (polling vs SSE)
```bash
cd q4_campuseats
uvicorn app:app --port 8001
locust -f locustfile.py PollingUser --host http://localhost:8001
locust -f locustfile.py SSEUser --host http://localhost:8001
```
Test settings: users 50, 100, 200, spawn rate 25/s, run time 60 s. Staleness = time between a status change on the server and the client seeing it (reported as `STALE` rows in Locust).

## Tests
The load tests above are the tests. Results tables are in the submitted Word/PDF file.
