# Changelog

Todos los cambios notables en este proyecto serán documentados en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Versionado Semántico](https://semver.org/lang/es/).

## [3.0.0] - 2024-02-14

### 🎉 Añadido

- **Formato de fecha mejorado**: Las fechas ahora se muestran en formato `DD/MM/AAAA HH:MM:SS` en lugar del timestamp ISO completo
- **Variables de entorno**: Implementación de archivo `.env` para configuración segura
- **Polling optimizado**: Intervalo de polling configurable (por defecto 12 horas en lugar de 1 minuto)
- **Dockerización completa**: 
  - `Dockerfile` optimizado para producción
  - `docker-compose.yml` para desarrollo local
  - Configuración lista para Render
- **Validación de configuración**: Script `validar_config.py` para verificar la configuración antes de desplegar
- **Documentación mejorada**: README.md completo con instrucciones de instalación y despliegue
- **Protección de archivos sensibles**: `.gitignore` completo para evitar subir credenciales
- **Manejo de errores robusto**: Reintentos automáticos cada 5 minutos en caso de error

### 🔄 Cambiado

- **Refactorización completa del código**:
  - Funciones modulares y reutilizables
  - Mejor separación de responsabilidades
  - Código más legible y mantenible
- **Intervalo de polling**: De 60 segundos a 12 horas (configurable)
- **Logging mejorado**: Mensajes más claros y informativos con timestamps
- **Formato de timestamps**: Conversión automática de ISO 8601 a formato legible

### 🔒 Seguridad

- **Externalización de secretos**: Todas las variables sensibles ahora están en `.env`
- **Credenciales protegidas**: Archivo `credenciales.json` excluido de Git
- **Validación de configuración**: Verificación de variables antes de ejecutar

### 📝 Documentación

- README.md completo con:
  - Instrucciones de instalación local
  - Guía de despliegue en Docker
  - Guía de despliegue en Render
  - Troubleshooting
  - Notas de seguridad
- CHANGELOG.md para trackear cambios
- `.env.example` como plantilla de configuración

### 🐛 Corregido

- Manejo de errores en formato de timestamps
- Validación de existencia de variables de entorno
- Limpieza del ID de carpeta de Drive (removido parámetro `?hl=es-419`)

---

## [2.0.0] - Fecha anterior

### Añadido

- Soporte para carpetas de Google Drive
- Creación automática de spreadsheets en carpeta específica
- Sistema de tracking de archivos procesados

---

## [1.0.0] - Fecha inicial

### Añadido

- Versión inicial del Robot Vigilante
- Monitoreo de logs en Cloud Storage
- Exportación a Google Sheets
- Procesamiento de mensajes de usuario y bot
