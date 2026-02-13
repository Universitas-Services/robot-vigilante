# 🤖 Robot Vigilante v3.0

Sistema automatizado para monitorear logs de Google Cloud Storage y registrarlos en Google Sheets con formato optimizado.

## 🎯 Características

- ✅ Monitoreo automático de logs en Google Cloud Storage
- ✅ Exportación a Google Sheets con formato legible
- ✅ Formato de fecha optimizado: `DD/MM/AAAA HH:MM:SS`
- ✅ Polling configurable (por defecto cada 12 horas)
- ✅ Variables de entorno para configuración segura
- ✅ Listo para dockerizar y desplegar en Render
- ✅ Manejo robusto de errores con reintentos automáticos

## 📋 Requisitos Previos

- Python 3.11+
- Cuenta de Google Cloud con permisos para:
  - Cloud Storage
  - Google Sheets API
  - Google Drive API
- Credenciales de cuenta de servicio (`credenciales.json`)

## 🚀 Instalación Local

### 1. Clonar el repositorio

```bash
git clone <tu-repositorio>
cd robot-vigilante
```

### 2. Crear entorno virtual

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo de ejemplo y configura tus variables:

```bash
cp .env.example .env
```

Edita el archivo `.env` con tus valores:

```env
BUCKET_NAME=tu-bucket-name
EMAIL_ADMIN=tu-email@ejemplo.com
DRIVE_FOLDER_ID=id-de-tu-carpeta-drive
CREDENTIALS_FILE=credenciales.json
POLLING_INTERVAL_HOURS=12
```

### 5. Agregar credenciales de Google Cloud

Coloca tu archivo `credenciales.json` en el directorio raíz del proyecto.

⚠️ **IMPORTANTE**: Asegúrate de que este archivo **NO** se suba a Git (está en `.gitignore`)

### 6. Ejecutar el robot

```bash
python backend_vigilante.py
```

## 🐳 Despliegue con Docker

### Construcción de la imagen

```bash
docker build -t robot-vigilante .
```

### Ejecución local con Docker

```bash
docker run -d \
  --name robot-vigilante \
  --env-file .env \
  -v $(pwd)/credenciales.json:/app/credenciales.json \
  -v $(pwd)/procesados.txt:/app/procesados.txt \
  robot-vigilante
```

## ☁️ Despliegue en Render

### 1. Preparar el repositorio

Sube tu código a GitHub/GitLab (asegúrate de NO incluir `.env` ni `credenciales.json`)

### 2. Crear nuevo servicio en Render

1. Ve a [render.com](https://render.com) y crea una nueva cuenta
2. Crea un nuevo **Background Worker**
3. Conecta tu repositorio
4. Configura el servicio:

**Build Command:**
```bash
pip install -r requirements.txt
```

**Start Command:**
```bash
python backend_vigilante.py
```

### 3. Configurar variables de entorno

En Render, ve a **Environment** y agrega:

```
BUCKET_NAME=frank-log
EMAIL_ADMIN=frank.paez@universitas.com
DRIVE_FOLDER_ID=1Z4cj2eWzsyEqgBjv2WwVLVjzfwmnfKum
POLLING_INTERVAL_HOURS=12
```

### 4. Agregar archivo de credenciales

**Opción A - Secret Files (Recomendado):**

1. Ve a **Secret Files** en Render
2. Crea un nuevo archivo secreto:
   - Filename: `credenciales.json`
   - Contents: Pega el contenido completo de tu archivo `credenciales.json`

**Opción B - Variable de entorno:**

1. Codifica tu archivo en base64:
   ```bash
   cat credenciales.json | base64
   ```
2. Agrega variable de entorno `GOOGLE_CREDENTIALS_BASE64` con el resultado
3. Modifica el script para decodificar (se puede agregar lógica adicional)

### 5. Desplegar

Haz clic en **Deploy** y el robot comenzará a funcionar en la nube.

## 📊 Formato de Salida

El robot genera un Google Sheet con las siguientes columnas:

| ID Sesión | Fecha y Hora | Autor | Mensaje | Archivo Log |
|-----------|--------------|-------|---------|-------------|
| abc-123 | 14/02/2026 15:30:45 | Usuario | Hola | log-001.json |
| abc-123 | 14/02/2026 15:30:47 | Bot | ¿En qué puedo ayudarte? | log-001.json |

## ⚙️ Configuración

### Variables de Entorno

| Variable | Descripción | Ejemplo | Requerida |
|----------|-------------|---------|-----------|
| `BUCKET_NAME` | Nombre del bucket de Cloud Storage | `frank-log` | ✅ |
| `EMAIL_ADMIN` | Email para compartir el spreadsheet | `admin@ejemplo.com` | ✅ |
| `DRIVE_FOLDER_ID` | ID de la carpeta de Drive | `1Z4cj2e...` | ✅ |
| `CREDENTIALS_FILE` | Ruta al archivo de credenciales | `credenciales.json` | ❌ (default) |
| `POLLING_INTERVAL_HOURS` | Horas entre cada revisión | `12` | ❌ (default) |

### Intervalo de Polling

Para cambiar el intervalo de polling, modifica la variable `POLLING_INTERVAL_HOURS`:

- `1` = Cada hora
- `6` = Cada 6 horas
- `12` = Cada 12 horas (recomendado)
- `24` = Una vez al día

## 🔧 Troubleshooting

### Error: "Variables de entorno faltantes"

**Solución:** Verifica que tu archivo `.env` existe y contiene todas las variables requeridas.

### Error: "Archivo de credenciales no encontrado"

**Solución:** Asegúrate de que `credenciales.json` está en el directorio raíz del proyecto.

### Error: "Error creando archivo en carpeta"

**Solución:** 
1. Verifica que el `DRIVE_FOLDER_ID` es correcto
2. Asegúrate de haber compartido la carpeta con el email de la cuenta de servicio:
   `automatizacion-sheets@universitas-fospuca-agentes.iam.gserviceaccount.com`

### El robot no encuentra archivos nuevos

**Solución:** 
1. Verifica que el `BUCKET_NAME` es correcto
2. Comprueba que la cuenta de servicio tiene permisos en el bucket
3. Revisa que hay archivos nuevos en el bucket

## 📝 Notas de Seguridad

- ⚠️ **NUNCA** subas el archivo `credenciales.json` a Git
- ⚠️ **NUNCA** subas el archivo `.env` a Git
- ✅ Usa variables de entorno para información sensible
- ✅ En producción, usa Secret Files o servicios de gestión de secretos

## 📈 Monitoreo

Para monitorear el robot en Render:

1. Ve a **Logs** en el dashboard de Render
2. Verás mensajes como:
   ```
   🔄 Iniciando ciclo de vigilancia - 14/02/2026 15:30:00
   👀 Buscando archivos nuevos...
   ⚡ Procesando log: log-001.json
   ✅ Guardadas 25 filas nuevas.
   💤 Próximo ciclo en 12h 0m
   ```

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo LICENSE para más detalles.

## 👤 Autor

Desarrollado para Universitas FOSPUCA

---

**¿Preguntas o problemas?** Abre un issue en el repositorio.
