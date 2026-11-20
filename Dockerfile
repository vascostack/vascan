FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .
ENTRYPOINT ["vascan"]

docker build -t vascan .
docker run --rm vascan --url https://target.com