# 🐳 Guía de Docker para Robot Vigilante

Esta guía te ayudará a ejecutar el proyecto correctamente usando Docker.

## 🚨 Error Común: Variables de Entorno Faltantes

Si ves el error:
```
❌ Error crítico de inicialización: ❌ Variables de entorno faltantes: ...
```

Es muy probable que estés ejecutando el contenedor manualmente con `docker run` sin pasarle el archivo de variables.

## ✅ La Solución Correcta

El proyecto está diseñado para funcionar con **Docker Compose**, que lee automáticamente tu archivo `.env`.

### 1. Asegúrate de tener tu configuración
Verifica que tienes el archivo `.env` y `credenciales.json` en la carpeta del proyecto.

### 2. Construir la imagen
```bash
docker-compose build
```

### 3. Ejecutar el robot
```bash
docker-compose up
```

Si quieres ejecutarlo en segundo plano (background):
```bash
docker-compose up -d
```

## ❌ La Forma Incorrecta (Evitar)
No uses `docker run` directamente a menos que sepas pasar manualmente las variables:

```bash
# ESTO FALLARÁ (no carga el .env)
docker run robot-vigilante

# ESTO ES COMPLICADO (no recomendado)
docker run --env-file .env -v $(pwd)/credenciales.json:/app/credenciales.json robot-vigilante
```

## 🛠️ Comandos Útiles

- **Ver logs**: `docker-compose logs -f`
- **Detener todo**: `docker-compose down`
- **Reconstruir sin caché**: `docker-compose build --no-cache`
