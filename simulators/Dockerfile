FROM python:3.12.3-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY iot_simulator.py agv_simulator.py load_generator.py ./
CMD ["python", "load_generator.py"]
