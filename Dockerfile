FROM python:3.12-slim
WORKDIR /repo
COPY studio/requirements.txt studio/requirements.txt
RUN pip install --no-cache-dir -r studio/requirements.txt
# the studio plus the pass outputs it seeds from
COPY studio studio
COPY AGENTS.md AGENTS.md
COPY knowledge knowledge
COPY subject subject
COPY templates templates
ENV STUDIO_DB=/data/studio.db
VOLUME /data
EXPOSE 8090
WORKDIR /repo/studio
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8090"]
