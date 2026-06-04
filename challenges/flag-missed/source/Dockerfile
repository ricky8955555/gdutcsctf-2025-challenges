FROM python:3.12-alpine

WORKDIR /app

COPY app/requirements.txt .
RUN pip install -r requirements.txt

COPY app/ .
ARG ATTACKR_FLAG
RUN echo $ATTACKR_FLAG > /flag

EXPOSE 8000

ENTRYPOINT [ "python3", "main.py" ]
