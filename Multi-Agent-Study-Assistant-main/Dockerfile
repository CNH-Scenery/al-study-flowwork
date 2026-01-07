# -----------------------------
# Multi-Agent-Study-Assistant
# n8n 전용 모드 - 경량화 Dockerfile
# -----------------------------

FROM python:3.11-slim

WORKDIR /app

# Python 설정
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 최소 의존성만 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 필수 파일만 복사
COPY app.py .
COPY agent_handler.py .
COPY config.py .
COPY services/ ./services/

# Streamlit 포트
EXPOSE 8501

# 실행
CMD ["streamlit", "run", "app.py", "--server.enableCORS", "false", "--server.enableXsrfProtection", "false"]
