FROM python:3.12-alpine

WORKDIR /app

RUN pip install --no-cache-dir pdm

COPY server/ .
RUN pdm install --prod -G report

COPY nekoqa1.yml config.yml

ARG ATTACKR_FLAG
RUN sed -i 's_flag{}_'"$ATTACKR_FLAG"'_' config.yml

EXPOSE 8000

ENTRYPOINT [ "pdm", "run", "uvicorn", "nekoqa.application:app", "--host", "0.0.0.0", "--port", "8000" ]
