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
}
