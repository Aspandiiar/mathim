# Mathim

Mathim turns a written mathematics question into an animated explainer. A signed-in learner chooses a difficulty and target duration, follows the generation progress, then opens the video and its Python source in their private Library.

## Architecture

```mermaid
flowchart LR
    Browser["Browser · Next.js UI"] -->|HTTPS| Proxy[Caddy]
    Proxy --> Web[Next.js]
    Proxy -->|/api| API[FastAPI]
    API <--> PG[(PostgreSQL)]
    Worker[Python worker] <-->|claim and update jobs| PG
    Worker <-->|plan, code, repair| LLM[DeepSeek]
    Worker -->|source on stdin| Sandbox["Isolated ManimGX 0.1.1 container"]
    Sandbox -->|report and bounded MP4| Worker
    Worker -->|boto3 upload| S3[(Private SeaweedFS bucket)]
    Proxy -->|signed video GET or range| S3
```

Next.js, TypeScript, Tailwind CSS, shadcn/ui and SWR implement Generate, the job detail view and Library. FastAPI uses SQLAlchemy and psycopg. Alembic versions the PostgreSQL schema. Python dependencies are locked with uv. All public browser traffic in deployment uses one HTTPS origin.

## Generation pipeline

```mermaid
flowchart TD
    Q[Queued prompt] --> P[Planner produces a validated JSON scene plan]
    P --> C[Coder writes a GeneratedScene in Python]
    C --> V[Check AST and scene contract]
    V -->|accepted| I[Inspect in a fresh container]
    I -->|layout passes| R[Render in a fresh container]
    V -->|invalid| F[Fixer receives plan, code and diagnostic]
    I -->|layout or execution error| F
    R -->|render error| F
    F -->|retries remain| V
    F -->|budget exhausted| Fail[Failed job with diagnostic]
    R -->|valid MP4| U[Upload object and commit key]
    U --> D[Done]
```

The worker claims the oldest queued row under `FOR UPDATE SKIP LOCKED`, changes it to `planning` and commits before contacting the model. Progress states include `coding`, `rendering`, `fixing` and `uploading`. A successful upload precedes the terminal database commit. Attempts are zero-based in the API. Short, medium and long request 15, 30 and 60 seconds. Actual length depends on the generated scene.

## Data and access

- **users** stores the integer primary key, unique normalized email, Argon2 password hash, active flag and creation time.
- **jobs** stores the UUID primary key, indexed owner foreign key, prompt, difficulty, duration, status, attempt, code, error, protected video path, storage object key and timestamps. One user owns many jobs. The foreign key cascades on user deletion.
- **Authentication** starts with registration or operator provisioning. Login verifies the Argon2 hash and issues an expiring signed JWT in a host-only HttpOnly, SameSite=Lax cookie. The cookie is Secure when the configured frontend origin uses HTTPS. Logout expires the cookie. Each job, video and event request checks the user and owner.
- **Progress** uses a credentialed EventSource on `GET /jobs/{id}/events`. FastAPI samples the row approximately once per second, yields named `status` events on change and heartbeats while idle, then closes on completion. The UI refetches the full record for code, errors and playback. SWR also refreshes active jobs periodically. Very short stages may occur between samples.
- **Video storage** uses `jobs/{uuid}/video.mp4` inside `mathim-videos`. After an ownership check, the API issues a ten-minute, path-style SigV4 redirect. Production signs against the public HTTPS origin and uploads against the internal storage endpoint. Caddy preserves the signing host, strips browser cookies on the storage hop, and forwards signed GET/HEAD requests for the video path. A signed URL grants access until expiry. Completed pre-storage jobs can play from their original local output directory when available.

## Local development

Install PostgreSQL, Docker, Node.js 24 or later and uv with Python 3.13. Run commands from the repository root unless the block changes directory.

1. Create a dedicated PostgreSQL database and application role. Copy `backend/.env.example` to `backend/.env`. Set its DSN, a random JWT secret, storage credentials and your DeepSeek key. Generate independent secrets with `openssl rand -hex 32`. The storage container reads the same S3 credentials as the backend.
2. Start storage, build the renderer and migrate the dedicated database.

   ```sh
   cd backend
   docker compose up -d storage
   docker build -t mathim-renderer:0.1 sandbox
   uv sync --frozen
   uv run alembic upgrade head
   uv run alembic check
   PYTHONPATH=src uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

3. In a second terminal run the worker.

   ```sh
   cd backend
   PYTHONPATH=src uv run python -m app.workers.job_worker
   ```

4. Start the frontend. Use `localhost` consistently for the browser and API so the cookie is sent.

   ```sh
   cd frontend
   cp -n .env.example .env.local
   npm ci
   npm run dev
   ```

   Open `http://localhost:3000`. Configure `FRONTEND_ORIGIN=http://localhost:3000` and `NEXT_PUBLIC_API_URL=http://localhost:8000` for this split-port setup. SeaweedFS mini initializes the bucket named by `S3_BUCKET`; its S3 port is bound to loopback.

5. Run the integration regression against a migrated test database. It opens an outer transaction and rolls its changes back. The two older top-level scripts use machine-specific files and live storage. Run this targeted command for routine checks.

   ```sh
   cd backend
   PYTHONPATH=src uv run python -m unittest discover -s tests
   ```

   From `frontend`, run `npm run lint`, `npx --no-install tsc --noEmit` and `npm run build`.

## Linux deployment

Use a dedicated Linux VM with Docker Compose, the gVisor `runsc` Docker runtime, a DNS name pointing at the host, and inbound TCP 80/443 for Caddy. The single-host MVP keeps PostgreSQL, SeaweedFS and the Docker socket off the public network. The trusted worker has administrative power over its Docker daemon. A separate renderer host or VM further reduces the impact of a worker compromise.

1. Copy the project to the VM, copy the root `.env.example` to `.env`, set mode 600, and populate every required value. Use random hex for the database password so it is URL-safe. Set `DOMAIN` to the bare public hostname, `DOCKER_GID` to `stat -c %g /var/run/docker.sock`, and supply the DeepSeek key to the worker. Keep the deployment environment out of version control.
2. Confirm `docker info --format '{{json .Runtimes}}'` contains `runsc`. Build the standalone renderer, then start the application.

   ```sh
   docker build -t mathim-renderer:0.1 backend/sandbox
   docker compose config --quiet
   docker compose up --build -d
   docker compose logs migrate
   docker compose exec api alembic current
   docker compose exec api python -m app.create_account
   ```

   The one-shot migration service applies `alembic upgrade head` after PostgreSQL is healthy. API and worker start after migration succeeds. The account command prompts for a presenter email and password. Public registration is closed in this configuration.
3. Open the HTTPS login page. Submit a short job, check its live status and source, then play and seek in Library. A signed-out request to `/api/jobs` should return 401. The protected redirect should use the same public hostname and the unsigned object path should return 403.
4. Named volumes persist the database, object store, worker output and Caddy certificates. Back up the database and object store together before upgrades. Recreate services with `docker compose up --build -d`. Use `docker compose stop` to suspend the stack and preserve data.

## Presentation deployment

The December 11 demonstration runs on the presenter’s Mac using a dedicated PostgreSQL instance, SeaweedFS volume, presenter account and production Next.js build. A temporary localhost.run tunnel terminates HTTPS. The gateway routes the app, API, SSE and signed video on the same origin. The live address is in `.demo/current-url.txt` and local sign-in details are in `.demo/login.txt`. Both are excluded from Git. The Mac, Docker and network connection must remain available. The presentation session is scheduled to close its tunnel at **14:30 Asia/Almaty on December 11, 2026**. Keep the lid open during the defense.

## Security and limitations

- Generated Python runs only inside fresh, unprivileged containers with no network, capabilities, host mounts, secrets or Docker socket. The root filesystem is read-only. Size-limited temporary filesystems hold the scene and render scratch data. The worker enforces CPU, RAM, process, execution-time, diagnostic and exported-file limits. It accepts a bounded MP4 stream under a worker-chosen filename. AST checks help catch unsupported code.
- The presentation uses Docker Desktop’s Linux VM and restricted presenter-only generation. Linux Compose requests gVisor for scene execution. Broader public access requires a separate isolation and capacity review. Each account defaults to two active jobs and ten submissions per rolling 24 hours. A database row lock serializes quota checks. The single API process limits login and registration attempts to thirty per minute across clients. Browser writes require JSON and the configured origin when supplied.
- A completed render demonstrates execution, layout checks and delivery. Mathematical correctness, visual clarity and timing still require human review. Model requests can fail and a scene can exhaust its repair budget. The worker retains workspaces and has no automatic retention policy.
- The queue has no lease or automatic recovery if the worker process dies mid-job. Inspect the affected row and output before resubmitting. SSE samples the latest state and has no durable event replay. For the defense, keep a completed Library item ready alongside live generation.
- The public presentation uses the Mac tunnel topology. The separate Linux Compose configuration requires a host with gVisor and public DNS for an end-to-end acceptance test.

## Five-minute defense

1. **0:00–0:40 · Problem.** Show the prompt for the area of a circle of radius two. Explain the goal of turning a verbal question into a visual explanation.
2. **0:40–1:30 · Demonstration.** Submit a short prompt while signed in. Open the completed circle animation from Library, play it, and expand the generated source.
3. **1:30–2:30 · AI design.** Trace the Planner, Coder and Fixer diagram. In the verified circle example, the worker completed the video on its second attempt. Explain what the inspector checks and where mathematical judgment still matters.
4. **2:30–3:30 · Systems design.** Trace one job from the locked queue row through status events, upload and authenticated playback. Explain why an independent worker keeps a render from holding an HTTP request open.
5. **3:30–4:30 · Trust boundary and evidence.** Show how source enters the container and how only a report and bounded MP4 return. Describe the trusted-scene test, the real AI render and the unsigned-object rejection.
6. **4:30–5:00 · Limits and next step.** Discuss variation in model output and recovery after an interrupted worker. Return to the video and ask whether the diagram actually explains the formula.
