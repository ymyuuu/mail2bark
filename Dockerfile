FROM python:3.13-slim
WORKDIR /service
RUN mkdir /state && chown 10001:10001 /state
COPY main.py .
USER 10001:10001
CMD ["python", "-Bu", "main.py"]
