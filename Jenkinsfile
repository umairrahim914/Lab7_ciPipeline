pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        sh '''
          python3 -m venv .venv
          . .venv/bin/activate
          pip install -r requirements.txt pip-audit
        '''
      }
    }
    stage('Checks') {
      parallel {
        stage('Pytest') {
          steps {
            sh '''
              . .venv/bin/activate
              python -m pytest tests -v
            '''
          }
        }
        stage('Pip Audit') {
          steps {
            sh '''
              . .venv/bin/activate
              pip-audit -r requirements.txt
            '''
          }
        }
      }
    }
  }
}