FROM python:3.12-alpine

WORKDIR /app

COPY server/requirements.txt .
RUN pip install -r requirements.txt

COPY server/ .
ARG ATTACKR_FLAG
RUN echo $ATTACKR_FLAG > /flag

EXPOSE 8000

ENTRYPOINT [ "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000" ]
