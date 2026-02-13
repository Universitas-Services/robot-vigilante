# Usar imagen base oficial de Python
FROM python:3.11-slim

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema necesarias
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos de requirements primero (para aprovechar cache de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto de los archivos del proyecto
COPY backend_vigilante.py .
COPY credenciales.json .

# Crear archivo para trackear logs procesados
RUN touch procesados.txt

# Variables de entorno (se pueden sobrescribir en Render)
ENV PYTHONUNBUFFERED=1

# Comando para ejecutar la aplicación
CMD ["python", "-u", "backend_vigilante.py"]
