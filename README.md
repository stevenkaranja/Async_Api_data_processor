# Async API Data Processor

A Python script that fetches, validates, and aggregates data from a paginated REST API using asynchronous concurrency. Demonstrates production-grade API consumption patterns: concurrent requests, retry with exponential backoff, per-record data validation, and structured CSV output.

---

## What It Does

- Fetches all users from the API and processes **only users with even IDs**
- Retrieves the **5 most recent posts** per selected user (ranked by ID as a recency proxy)
- Retrieves the **3 most recent comments** per post
- Validates data integrity at each stage — partial failures are logged and skipped without halting the pipeline
- Writes all processed records to a single flat CSV file
- Logs all events to both the console and `app.log`

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.9+ |
| Concurrency | `asyncio` + `aiohttp` |
| Output | CSV (built-in `csv` module) |
| Logging | Built-in `logging` module |
| API | [JSONPlaceholder](https://jsonplaceholder.typicode.com) |

---

## Output Format

Each row in `output.csv` represents one comment and includes:

| Column | Description |
|--------|-------------|
| `user_id` | User ID |
| `user_name` | User display name |
| `post_id` | Post ID |
| `post_title` | Post title |
| `comment_id` | Comment ID |
| `comment_body` | Comment text |
| `comment_email` | Comment author email |

---

## Setup

```bash
git clone https://github.com/stevenkaranja/async-api-data-processor.git
cd async-api-data-processor
pip install -r requirements.txt
python main.py
```

Output files written to the project directory:
- `output.csv` — all processed records
- `app.log` — full execution log

---

## Project Structure

```
├── main.py           # Core processing script
├── requirements.txt  # aiohttp
├── output.csv        # Sample output
├── app.log           # Sample log output
└── README.md
```

---

## Design Decisions

**Why `asyncio` over threading?** The workload is entirely I/O-bound — every operation is a network request. `asyncio` with `aiohttp` handles concurrent requests without the overhead of thread creation and context switching. `asyncio.gather()` fans out all user processing tasks simultaneously, reducing total runtime proportionally to the number of users.

**Why IDs as a recency proxy?** The JSONPlaceholder API does not expose timestamps for posts or comments. Sequential integer IDs are a reliable recency signal for this data source — higher ID means more recently created.

**Why not stop on validation failures?** Real API responses contain incomplete or malformed records. Halting on first error would discard all successfully processed data. This implementation logs each failure and continues, producing the best possible output from available data — the same resilience pattern used in production ETL pipelines.

**Why retry with exponential backoff?** Transient network errors and rate limits are expected in any API integration. Retrying with increasing delays (1s, 2s, 4s) handles these without hammering the API on failure. After 3 attempts, the request is abandoned and logged as an error rather than crashing the process.

---

## License

MIT
