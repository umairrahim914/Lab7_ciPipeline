pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        sh '''
          if [ ! -d ".venv" ]; then
            python -m venv .venv
          fi
          . .venv/Scripts/activate
          pip install --no-cache-dir -r requirements.txt
        '''
      }
    }
    stage('Risk Score') {
      steps {
        sh '''
          git fetch origin main:refs/remotes/origin/main || true
          . .venv/Scripts/activate
          python ml/generate_history.py
          python ml/train.py
          python ml/predict_risk.py origin/main
          python ml/flaky.py
        '''
        script {
          env.RISK = readFile('risk_level.txt').trim()
        }
      }
    }
    stage('Lint and Test') {
      parallel {
        stage('Lint') {
          steps {
            sh '''
              . .venv/Scripts/activate
              flake8 app tests --max-line-length 100
            '''
          }
        }
        stage('Test') {
          steps {
            sh '''
              . .venv/Scripts/activate
              if [ "$RISK" = "LOW" ]; then
                python -m pytest tests -m core -v
              else
                python -m pytest tests -v
              fi
            '''
          }
        }
      }
    }
    stage('Performance Gate') {
      when {
        expression { env.CHANGE_ID != null && env.CHANGE_ID.trim() != '' }
      }
      steps {
        sh '''
          . .venv/Scripts/activate
          git checkout origin/main -- app
          python -m perf.measure perf/baseline.json
          git checkout HEAD -- app
          python -m perf.measure perf/current.json
          python -m perf.perf_gate
        '''
      }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'risk_comment.md,quarantine.txt', allowEmptyArchive: true
    }
    failure {
      sh '''
        echo "--- risk_comment.md ---"
        cat risk_comment.md || true
        echo "--- quarantine.txt ---"
        cat quarantine.txt || true
      '''
    }
  }
}