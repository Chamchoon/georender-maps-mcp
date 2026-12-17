FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml server.py README.md SKILL.md DIRECTOR_SPEC.md glama.json ./
RUN pip install --no-cache-dir .

ENV GEORENDER_BASE_URL=https://bots-server.tailde527d.ts.net
CMD ["python", "server.py"]
