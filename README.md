# Job Feed API

FastAPI backend for searching 325 fictional job posts from `data/jobs.json`.

## Local setup

Use Python 3.14.10 to match Render. From the repository root, run `python -m venv .venv`. Activate it with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux.

```sh
python -m pip install -r requirements.txt
python -m jobfeed.api
```

## API usage

`GET /jobs` returns a JSON array of deduplicated jobs, newest first. All query parameters are optional.

| Parameter | Behavior |
| --- | --- |
| `city` | Matches a city case-insensitively and accepts aliases such as `Bangalore`. |
| `q` | Matches part of the job title, case-insensitively. |
| `fresher_only` | Defaults to `true` for jobs accepting zero or one year of experience. Set it to `false` to include all experience levels. |

- [Default fresher feed](http://127.0.0.1:8000/jobs)
- [Pune analyst jobs at all experience levels](http://127.0.0.1:8000/jobs?city=Pune&q=analyst&fresher_only=false)
- [Interactive API docs](http://127.0.0.1:8000/docs)

The API returns `[]` when no jobs match and HTTP `422` when `fresher_only` is invalid.

## Tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Deploy to Render

Push the repository to a Git provider connected to Render. In the Render dashboard, choose **New → Blueprint** and select the repository. The root `render.yaml` configures a free Python web service with the commands below and uses `/jobs` as its health check. [Render Blueprint setup](https://render.com/docs/infrastructure-as-code)

| Setting | Value |
| --- | --- |
| Build command | `python -m pip install -r requirements.txt` |
| Start command | `python -m uvicorn jobfeed.api:app --host 0.0.0.0 --port $PORT` |

After the deploy succeeds, append `/jobs` or `/docs` to the service URL.
