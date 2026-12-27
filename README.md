# Assignment Submission Portal

Pushes to `lab/docker-jenkins` trigger the Jenkins pipeline through the GitHub webhook. Check the build log for `Started by GitHub push` to verify the trigger.

The Flask portal stores submissions in SQLite under DATA_DIR and listens on PORT (default 5000). The container uses /data/submissions.db. Both launch methods share the csc418-practice-data volume. Only one portal can bind host port 5000 at a time.

## Lab evidence

[Source branch](https://github.com/Eman-farooq/assignment-submission-portal/tree/lab/docker-jenkins) · [Passing commit](https://github.com/Eman-farooq/assignment-submission-portal/commit/0cf6ca5c7492ed767b6773248ee00c3f2ec30e42)

### GitHub delivery and automatic deployment

The first ping timed out. GitHub delivered the retried ping and the following push successfully. The push started Jenkins build #2 on the Windows agent. Both test runs passed all three tests. The container became healthy and the HTTP check succeeded.

![GitHub push and ping retry](screenshots/01-webhook.jpg)

![Jenkins build 2 started by GitHub](screenshots/02-trigger.jpg)

![Build 2 passed the health check](screenshots/03-passing.jpg)

### Saved submission

The portal stored LAB-002 after build #2 deployed.

![LAB-002 before the failure test](screenshots/04-before.jpg)

### Failure and recovery

Build #3 used Jenkins Replay to change the required-field message to "Fields missing." in the checkout. The registration test expected "All fields are required." and failed. Jenkins skipped deployment. Container 58f9338da8b5 continued to run image csc418-portal:2 and serve LAB-002.

![Missing registration test failed](screenshots/05-failure.jpg)

![Deploy skipped and build failed](screenshots/06-skipped.jpg)

![Record after failed build](screenshots/07-retained.jpg)

Build #4 was a manual run of the original pipeline with a fresh checkout. Both sets of three tests passed. Container 90a6129b9b1f ran image csc418-portal:4 and retained LAB-002. A subsequent [regression push](https://github.com/Eman-farooq/assignment-submission-portal/commit/905861188c18d0a75b394224855e1808ea2d1d4e) triggered build #5 automatically. The missing-registration test failed, two tests passed and deployment was skipped. Builds #6 and #7 also blocked the regression. The fix restores the expected message in app.py.

![Healthy deployment on build 4](screenshots/08-recovery.jpg)

![Record after deployment](screenshots/09-after.jpg)

### Docker and Compose persistence

This separate run used the same build #2 image on port 5097 with its own named volume, csc418-proof-data. The HTTP check found LAB-5097 after replacing the Docker container and again after Compose down and up. The two container IDs show that Docker created a new container. [Captured command output](screenshots/persistence.txt)

![Docker replacement, Compose restart and volume inspection](screenshots/10-volume.jpg)


### Build history

![Jenkins test trend across four builds](screenshots/11-history.jpg)


## Docker Hub publishing

On the Windows agent, configure a Jenkins username/password credential with ID `dockerhub`. Use a Docker ID and a scoped Docker Hub token with read/write access. Never add the token to this repository. Run the job once to load its parameters and then select **Build with Parameters** and enable **PUBLISH_TO_HUB**. When enabled, publication runs only after the pipeline succeeds, including the Compose health check and HTTP request.

The pipeline pushes `<docker-id>/assignment-submission-portal:<full-commit-sha>` and checks the remote manifest. A failed login, push or manifest check fails the build. The local Docker CLI login uses a temporary configuration. A successful local deployment alone does not confirm a registry push.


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

