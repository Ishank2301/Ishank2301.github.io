FROM mcr.microsoft.com/playwright/python:v1.55.0-noble AS browser
WORKDIR /tests
RUN pip install --no-cache-dir playwright==1.55.0
COPY checks/portfolio.py /tests/check.py
ENTRYPOINT ["python", "/tests/check.py"]
FROM node:24-bookworm-slim AS client
WORKDIR /src
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM python:3.12-slim AS package
WORKDIR /src
COPY --from=client /src/dist dist/
COPY inbox/ inbox/
COPY checks/release.py checks/release.py
RUN python checks/release.py /release && pip install --no-cache-dir --prefix=/install -r inbox/requirements.txt

FROM python:3.12-slim AS runtime
WORKDIR /app
COPY --from=package /install /usr/local
COPY --from=package /release /app
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=4s --timeout=4s --retries=15 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=3)"
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]
