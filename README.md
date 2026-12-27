# Assignment Submission Portal

Pushes to `lab/docker-jenkins` trigger the Jenkins pipeline through the GitHub webhook. Check the build log for `Started by GitHub push` to verify the trigger.

The Flask portal stores submissions in SQLite under DATA_DIR and listens on PORT (default 5000). The container uses /data/submissions.db. Both launch methods share the csc418-practice-data volume. Only one portal can bind host port 5000 at a time.

## Docker

Run from the repository root with Docker Desktop running in Linux container mode. If Compose is running, stop it first with docker compose down.

```sh
docker build -t csc418-portal:local .
docker run --rm csc418-portal:local python -m pytest -q
docker volume create csc418-practice-data
docker run -d --name csc418-manual -p 127.0.0.1:5000:5000 -v csc418-practice-data:/data csc418-portal:local
```

Open [the portal](http://127.0.0.1:5000/), save a submission with a unique title, then replace the container.

```sh
docker rm -f csc418-manual
docker run -d --name csc418-manual -p 127.0.0.1:5000:5000 -v csc418-practice-data:/data csc418-portal:local
```

Refresh the page and check the title. Run docker rm -f csc418-manual before switching to Compose.

## Compose

```sh
docker compose up -d --build
docker compose run --rm test
docker compose ps
docker compose down
docker compose up -d --wait
docker volume ls
docker volume inspect csc418-practice-data
```

Check the saved title again. Compose may warn that Docker created the shared volume. The test service has no submissions volume and each test uses its own temporary database. Avoid docker compose down -v when keeping data, as it requests removal of declared volumes.

## Jenkins

Use a trusted agent labeled docker-lab on the Docker host with Git, Docker Compose v2 or later and curl. Install Pipeline, Git, GitHub and JUnit plugins. Configure a Pipeline job using Pipeline script from SCM, Git, the repository URL, the branch containing these files and Jenkinsfile. Enable GitHub hook trigger for GITScm polling. Configure a GitHub push webhook through an HTTPS relay to /github-webhook/ and check the delivery response. Keep credentials in Jenkins. Run only trusted branches on the Docker agent.

Each build tags an image with its build number. Both test stages publish JUnit reports and clean up containers. Deployment requires both tests to pass. The final stage waits for container health and checks the published HTTP endpoint.

For the demo, push a passing change, save a submission, then introduce a validation regression on the demo branch. Verify the failed test, skipped deployment and saved title. Revert the regression and verify a successful deployment with the same title. Capture the webhook, all three builds and persistence checks without exposing secrets.

# Assignment Submission Portal

## Project description
A Flask web portal that accepts a student's name, registration number, assignment title, and submission URL. It validates required fields and URLs, saves valid submissions in SQLite, and displays saved records.

## Requirements
- Python 3.10 or newer
- Git
- Flask and pytest (installed from requirements.txt)

## Setup on Windows PowerShell
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the portal
```powershell
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## Run tests
```powershell
python -m pytest -v
```
Generate actual JUnit results:
```powershell
python -m pytest -v --junitxml=report.xml
```

## Start the local report receiver
In a second terminal with the virtual environment activated:
```powershell
python receiver.py
```
Receiver health check: http://127.0.0.1:5001/health

Send a locally generated test report:
```powershell
python send_report.py
```
The receiver saves the received JSON to `test-report.json`.

## GitHub Actions
The workflow in `.github/workflows/ci.yml` runs on every push to `main`. To deliver reports automatically to your computer, configure a GitHub self-hosted runner on the same computer and keep both the runner and receiver running during the demonstration. A GitHub-hosted runner's localhost is not your computer's localhost.

## Required demonstration
1. Push a passing revision.
2. Introduce a temporary defect and push it; the test workflow must fail and report the failure.
3. Fix the defect and push again; the workflow must pass.
4. Show the GitHub Actions results and the automatically updated local `test-report.json`.

## Security note
Do not commit passwords, access tokens, or email credentials.
