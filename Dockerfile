FROM node:22-slim AS ui
WORKDIR /build
COPY package*.json ./
RUN npm ci
COPY web web
COPY v2 v2
COPY exports/decisions.csv exports/decisions.csv
COPY results results
RUN node web/build.mjs
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY research research
COPY benchmark.py .
COPY results results
COPY --from=ui /build/dist dist
USER 65534
EXPOSE 8000
CMD ["uvicorn","research.api:app","--host","0.0.0.0","--port","8000"]
