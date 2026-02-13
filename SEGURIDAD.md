# 🔒 GUÍA DE SEGURIDAD - Robot Vigilante v3.0

## ⚠️ REGLAS DE ORO (NUNCA ROMPER)

### 1. ❌ NUNCA subir a Git:
- `credenciales.json` - Contiene la clave privada de tu cuenta de servicio
- `.env` - Contiene configuración sensible de tu proyecto
- `procesados.txt` - Puede contener información sobre tu infraestructura

### 2. ✅ SIEMPRE verificar antes de commit:
```bash
# Verifica qué archivos vas a subir
git status

# Si ves credenciales.json o .env, DETENTE
# Verifica que .gitignore está configurado correctamente
cat .gitignore
```

### 3. 🔍 VERIFICAR el .gitignore:
```bash
# El .gitignore debe incluir:
.env
.env.local
credenciales.json
*.json
procesados.txt
```

---

## 🛡️ Mejores Prácticas de Seguridad

### 1. Credenciales de Google Cloud

#### ✅ Hacer:
- Mantener `credenciales.json` SOLO en tu máquina local
- Usar Secret Files en Render para despliegue
- Rotar credenciales periódicamente (cada 90 días)
- Limitar permisos de la cuenta de servicio al mínimo necesario

#### ❌ NO Hacer:
- Compartir credenciales por email o chat
- Subir credenciales a GitHub/GitLab
- Usar las mismas credenciales para múltiples proyectos
- Dar permisos de admin si no es necesario

### 2. Variables de Entorno

#### ✅ Configuración Segura:

**Desarrollo Local:**
```env
# .env (NO subir a Git)
BUCKET_NAME=frank-log
EMAIL_ADMIN=frank.paez@universitas.com
DRIVE_FOLDER_ID=1Z4cj2eWzsyEqgBjv2WwVLVjzfwmnfKum
```

**Producción (Render):**
- Configura las variables directamente en el dashboard
- Usa Secret Files para archivos como credenciales
- Nunca hardcodees valores sensibles en el código

### 3. Permisos de la Cuenta de Servicio

Verifica que tu cuenta de servicio tiene SOLO estos permisos:

```
✅ Cloud Storage - Storage Object Viewer (para leer logs)
✅ Google Sheets API - Acceso completo
✅ Google Drive API - Acceso para crear/editar archivos
```

#### Cómo verificar en Google Cloud Console:
1. Ve a IAM & Admin → Service Accounts
2. Encuentra `automatizacion-sheets@...`
3. Verifica roles asignados
4. Remueve cualquier rol innecesario

### 4. Compartir Carpeta de Drive

#### ✅ Método Correcto:
```
1. Ir a Google Drive
2. Clic derecho en la carpeta → Compartir
3. Agregar: automatizacion-sheets@universitas-fospuca-agentes.iam.gserviceaccount.com
4. Rol: Editor
5. Desmarcar "Notificar personas"
```

#### ❌ NO Hacer:
- Hacer la carpeta pública
- Compartir con "Cualquiera con el enlace"
- Dar permisos de propietario

---

## 🔐 Rotación de Credenciales

### Cuándo rotar:
- ✅ Cada 90 días (recomendado)
- ✅ Si sospechas que fueron comprometidas
- ✅ Si un miembro del equipo deja el proyecto
- ✅ Después de un incidente de seguridad

### Cómo rotar:

#### 1. Generar nuevas credenciales:
```bash
# En Google Cloud Console:
# IAM & Admin → Service Accounts → Tu cuenta → Keys → Add Key → Create new key
# Descargar el JSON
```

#### 2. Actualizar en producción:
```bash
# En Render:
# Dashboard → Service → Secret Files → Edit credenciales.json
# Pegar nuevo contenido → Save
```

#### 3. Eliminar credenciales antiguas:
```bash
# En Google Cloud Console:
# IAM & Admin → Service Accounts → Tu cuenta → Keys → Delete old key
```

---

## 🚨 Qué Hacer Si Expones Credenciales

### ⏰ ACCIÓN INMEDIATA (primeros 5 minutos):

1. **REVOCAR la clave comprometida:**
   ```
   Google Cloud Console → IAM & Admin → Service Accounts 
   → Tu cuenta → Keys → DELETE la clave expuesta
   ```

2. **Generar nueva clave:**
   - Add Key → Create new key → JSON
   - Guardar en lugar seguro

3. **Actualizar en todos los lugares:**
   - Máquina local: Reemplazar `credenciales.json`
   - Render: Actualizar Secret File
   - Docker: Reconstruir con nuevas credenciales

### 📧 NOTIFICAR:

4. **Informar al equipo:**
   - Notificar a tu equipo sobre el incidente
   - Documentar qué pasó y cómo se resolvió

5. **Revisar accesos:**
   - Verificar logs de acceso en Google Cloud
   - Buscar actividad sospechosa
   - Auditar qué recursos fueron accedidos

---

## 🔍 Auditoría de Seguridad

### Checklist Mensual:

```bash
□ Verificar permisos de cuenta de servicio
□ Revisar logs de acceso en Google Cloud
□ Confirmar que .gitignore está actualizado
□ Validar que no hay credenciales en Git:
  git log --all --full-history -- '*credenciales.json'
□ Verificar que Secret Files en Render están actualizados
□ Confirmar que el archivo .env local no fue commiteado
□ Revisar accesos a la carpeta de Drive
```

### Script de Auditoría Rápida:

```bash
#!/bin/bash
echo "🔍 Auditoría de Seguridad"
echo "========================"

# Verificar .gitignore
if grep -q "credenciales.json" .gitignore; then
    echo "✅ credenciales.json en .gitignore"
else
    echo "❌ PELIGRO: credenciales.json NO está en .gitignore"
fi

if grep -q ".env" .gitignore; then
    echo "✅ .env en .gitignore"
else
    echo "❌ PELIGRO: .env NO está en .gitignore"
fi

# Buscar archivos sensibles en Git
if git ls-files | grep -q "credenciales.json"; then
    echo "❌ PELIGRO: credenciales.json está en Git!"
else
    echo "✅ credenciales.json NO está en Git"
fi

if git ls-files | grep -q "^\.env$"; then
    echo "❌ PELIGRO: .env está en Git!"
else
    echo "✅ .env NO está en Git"
fi

echo "========================"
echo "Auditoría completada"
```

---

## 📚 Recursos Adicionales

### Documentación Oficial:
- [Google Cloud - Mejores Prácticas de Seguridad](https://cloud.google.com/security/best-practices)
- [OWASP - Manejo de Secretos](https://owasp.org/www-community/vulnerabilities/Use_of_hard-coded_password)

### Herramientas Útiles:
- [git-secrets](https://github.com/awslabs/git-secrets) - Previene commits de secretos
- [detect-secrets](https://github.com/Yelp/detect-secrets) - Detecta secretos en código
- [gitleaks](https://github.com/gitleaks/gitleaks) - Audita repositorio en busca de secretos

---

## 🎯 Resumen: Reglas de Seguridad

| Acción | Permitido | Prohibido |
|--------|-----------|-----------|
| Subir código a Git | ✅ `backend_vigilante.py` | ❌ `credenciales.json` |
| Compartir configuración | ✅ `.env.example` | ❌ `.env` |
| Usar variables de entorno | ✅ Render Dashboard | ❌ Hardcoded en código |
| Rotar credenciales | ✅ Cada 90 días | ❌ Nunca rotar |
| Compartir Drive | ✅ Con cuenta de servicio | ❌ Público |
| Permisos mínimos | ✅ Solo lo necesario | ❌ Admin completo |

---

**Recuerda: La seguridad es responsabilidad de todos. En caso de duda, consulta con tu equipo. 🔒**
