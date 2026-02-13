# 🚀 GUÍA DE INICIO RÁPIDO - Robot Vigilante v3.0

## ✨ Cambios Principales de la v3.0

### 1. 📅 Formato de Fecha Mejorado
- **Antes**: `2024-02-14T15:30:45.123Z`
- **Ahora**: `14/02/2024 15:30:45`

### 2. 🔒 Seguridad Mejorada
- Variables sensibles movidas a `.env`
- Archivo `credenciales.json` protegido por `.gitignore`
- Configuración externalizada para mayor seguridad

### 3. ⏰ Polling Optimizado
- **Antes**: Cada 1 minuto (60 segundos)
- **Ahora**: Cada 12 horas (43,200 segundos)
- ✅ **Configurable** a través de `POLLING_INTERVAL_HOURS`

### 4. 🐳 Listo para Docker y Render
- Dockerfile optimizado incluido
- docker-compose.yml para desarrollo local
- render.yaml para despliegue automático

---

## 🎯 Inicio Rápido (3 pasos)

### Paso 1: Configurar Variables de Entorno

```bash
# Renombrar el archivo de ejemplo
mv .env.example .env

# Editar con tus valores (ya están pre-configurados para ti)
# BUCKET_NAME=frank-log
# EMAIL_ADMIN=frank.paez@universitas.com
# DRIVE_FOLDER_ID=1Z4cj2eWzsyEqgBjv2WwVLVjzfwmnfKum
# POLLING_INTERVAL_HOURS=12
```

### Paso 2: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 3: Ejecutar

```bash
# Opcional: Validar configuración primero
python validar_config.py

# Ejecutar el robot
python backend_vigilante.py
```

---

## 🐳 Despliegue Rápido con Docker

### Opción A: Docker simple

```bash
# Construir imagen
docker build -t robot-vigilante .

# Ejecutar
docker run -d \
  --name robot-vigilante \
  --env-file .env \
  -v $(pwd)/credenciales.json:/app/credenciales.json \
  robot-vigilante
```

### Opción B: Docker Compose (Recomendado)

```bash
# Un solo comando
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener
docker-compose down
```

---

## ☁️ Despliegue en Render (3 pasos)

### 1. Sube tu código a GitHub
```bash
git init
git add .
git commit -m "Robot Vigilante v3.0"
git remote add origin <tu-repositorio>
git push -u origin main
```

### 2. Crea el servicio en Render
1. Ve a [render.com](https://render.com)
2. New → Background Worker
3. Conecta tu repositorio
4. Render detectará automáticamente el `render.yaml`

### 3. Agrega el archivo de credenciales
1. Dashboard → Tu Servicio → Secret Files
2. Add Secret File
3. Filename: `credenciales.json`
4. Contents: [pega el contenido]
5. Save

¡Listo! El robot comenzará a funcionar automáticamente.

---

## 📊 Monitoreo

### Logs en Render
```
🔄 Iniciando ciclo de vigilancia - 14/02/2026 15:30:00
👀 Buscando archivos nuevos...
⚡ Procesando log: log-001.json
   📂 Archivo existente encontrado: Historial - frank-log
   ✅ Guardadas 15 filas nuevas.
💤 Próximo ciclo en 12h 0m
📅 Próxima ejecución: 15/02/2026 03:30:00
```

### Ver estado en Google Sheets
El spreadsheet se actualiza automáticamente con formato:

| ID Sesión | Fecha y Hora | Autor | Mensaje | Archivo Log |
|-----------|--------------|-------|---------|-------------|
| abc-123 | 14/02/2026 15:30:45 | Usuario | Hola | log-001.json |

---

## 🔧 Ajustar el Intervalo de Polling

Edita el `.env`:

```env
# Cada hora
POLLING_INTERVAL_HOURS=1

# Cada 6 horas
POLLING_INTERVAL_HOURS=6

# Cada 12 horas (recomendado para Render)
POLLING_INTERVAL_HOURS=12

# Una vez al día
POLLING_INTERVAL_HOURS=24
```

---

## ⚠️ Importante

### NO subir a Git:
- ❌ `.env` (contiene configuración sensible)
- ❌ `credenciales.json` (contiene claves privadas)
- ❌ `procesados.txt` (archivo de estado local)

### SÍ subir a Git:
- ✅ `.env.example` (plantilla sin datos sensibles)
- ✅ `.gitignore` (protege archivos sensibles)
- ✅ Todo el resto del código

---

## 📞 Soporte

Si encuentras problemas:

1. **Valida tu configuración:**
   ```bash
   python validar_config.py
   ```

2. **Revisa el README.md completo** para troubleshooting detallado

3. **Verifica los logs** para entender qué está pasando

---

## 📝 Archivos Incluidos

```
robot-vigilante-v3.0/
├── backend_vigilante.py      # Script principal refactorizado
├── requirements.txt           # Dependencias de Python
├── .env.example              # Plantilla de configuración
├── .gitignore                # Protección de archivos sensibles
├── Dockerfile                # Para construir imagen Docker
├── docker-compose.yml        # Para desarrollo local con Docker
├── render.yaml               # Configuración de Render
├── validar_config.py         # Script de validación
├── credenciales.json         # Credenciales de Google Cloud
├── README.md                 # Documentación completa
├── CHANGELOG.md              # Historial de cambios
└── QUICKSTART.md            # Esta guía
```

---

**¡Disfruta tu Robot Vigilante v3.0! 🤖✨**
