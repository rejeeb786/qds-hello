FROM registry.access.redhat.com/ubi9/python-311
COPY app.py qds.png ./
EXPOSE 8080
CMD ["python", "app.py"]
