def runCommand(String command) {
    if (isUnix()) {
        sh command
    } else {
        bat command
    }
}

def checkPortal(String method) {
    def id = "csc418-${method}-${env.BUILD_NUMBER}"
    def report = "results-${method}.xml"
    if (fileExists(report)) { error("Old report still present") }
    try {
        if (method == 'docker') {
            runCommand("docker run --name ${id} ${env.PORTAL_IMAGE} python -m pytest -q --junitxml=/tmp/results.xml")
        } else {
            runCommand("docker compose run -T --name ${id} test")
        }
    } finally {
        try {
            runCommand("docker cp ${id}:/tmp/results.xml ${report}")
            junit testResults: report, keepLongStdio: false
        } finally {
            runCommand("docker rm -f ${id}")
        }
    }
}

pipeline {
    agent { label 'docker-lab' }
    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
        skipStagesAfterUnstable()
    }
    parameters {
        booleanParam(name: 'PUBLISH_TO_HUB', defaultValue: false, description: 'Publish the healthy image to Docker Hub using credential dockerhub')
    }
    triggers { githubPush() }
    environment { PORTAL_IMAGE = "csc418-portal:${BUILD_NUMBER}" }
    stages {
        stage('Checkout and Docker Check') {
            steps {
                deleteDir()
                checkout scm
                script {
                    runCommand('docker version')
                    runCommand('docker compose version')
                }
            }
        }
        stage('Build') {
            steps { script { runCommand("docker build -t ${env.PORTAL_IMAGE} .") } }
        }
        stage('Test with Docker') {
            steps { script { checkPortal('docker') } }
        }
        stage('Test with Compose') {
            steps { script { checkPortal('compose') } }
        }
        stage('Deploy') {
            steps { script { runCommand('docker compose up -d --no-build portal') } }
        }
        stage('Health Check') {
            steps {
                script {
                    runCommand('docker compose up -d --no-build --wait --wait-timeout 60 portal')
                    runCommand('curl -fsS --max-time 10 http://127.0.0.1:5000/ -o health.html')
                }
            }
        }
    }
    post {
        success {
            script {
                if (params.PUBLISH_TO_HUB) {
                    withCredentials([usernamePassword(credentialsId: 'dockerhub',
                                     usernameVariable: 'HUB_USER', passwordVariable: 'HUB_TOKEN')]) {
                        powershell '''
                            $ErrorActionPreference = 'Stop'
                            $sha = (git rev-parse HEAD).Trim()
                            if ($LASTEXITCODE -ne 0 -or $sha -notmatch '^[0-9a-f]{40}$') {
                                throw 'Cannot resolve checkout SHA'
                            }
                            $repo = "$env:HUB_USER/assignment-submission-portal"
                            $image = "${repo}:$sha"
                            $cfg = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString())
                            New-Item -ItemType Directory -Path $cfg | Out-Null
                            try {
                                # Use a separate, short-lived CLI config for this push.
                                '{"auths":{"https://index.docker.io/v1/":{}}}' | Set-Content (Join-Path $cfg 'config.json') -Encoding ascii
                                $env:HUB_TOKEN | docker --config $cfg login -u $env:HUB_USER --password-stdin
                                if ($LASTEXITCODE -ne 0) { throw 'Docker Hub login failed' }
                                docker tag $env:PORTAL_IMAGE $image
                                if ($LASTEXITCODE -ne 0) { throw 'Image tagging failed' }
                                docker --config $cfg push $image
                                if ($LASTEXITCODE -ne 0) { throw 'Docker Hub push failed' }
                                docker --config $cfg manifest inspect $image | Out-Null
                                if ($LASTEXITCODE -ne 0) { throw 'Remote image verification failed' }
                                Write-Output "Verified Docker Hub image at commit $sha"
                            } finally {
                                Remove-Item -LiteralPath (Join-Path $cfg 'config.json') -Force -ErrorAction SilentlyContinue
                                Remove-Item -LiteralPath $cfg -Force -ErrorAction SilentlyContinue
                            }
                        '''
                    }
                }
            }
        }
    }
}
