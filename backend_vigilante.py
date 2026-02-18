import time
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import gspread
from google.cloud import storage
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# --- CONFIGURACIÓN DESDE .ENV ---
BUCKET_NAME = os.getenv("BUCKET_NAME")
EMAIL_ADMIN = os.getenv("EMAIL_ADMIN")
DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID")
CREDENTIALS_FILE = os.getenv("CREDENTIALS_FILE", "credenciales.json")
POLLING_INTERVAL_HOURS = int(os.getenv("POLLING_INTERVAL_HOURS", "12"))

# Configurar permisos de Google Cloud
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/cloud-platform"
]

# Archivo para trackear logs procesados
PROCESSED_FILE = "procesados.txt"


def validar_configuracion():
    """Valida que todas las variables de entorno necesarias estén configuradas."""
    variables_requeridas = {
        "BUCKET_NAME": BUCKET_NAME,
        "EMAIL_ADMIN": EMAIL_ADMIN,
        "DRIVE_FOLDER_ID": DRIVE_FOLDER_ID
    }
    
    faltantes = [var for var, valor in variables_requeridas.items() if not valor]
    
    if faltantes:
        # DEBUG: Imprimir variables disponibles (solo nombres por seguridad)
        print(f"   🔍 DEBUG: Variables de entorno detectadas: {list(os.environ.keys())}")
        
        raise ValueError(
            f"❌ Variables de entorno faltantes: {', '.join(faltantes)}\n"
            f"Por favor, configura estas variables en tu archivo .env\n"
            f"💡 SI ESTÁS EN DOCKER: Asegúrate de usar 'docker-compose up' y NO 'docker run' directamente."
        )
    
    if not Path(CREDENTIALS_FILE).exists():
        raise FileNotFoundError(
            f"❌ Archivo de credenciales no encontrado: {CREDENTIALS_FILE}\n"
            f"Asegúrate de que el archivo existe en el directorio del proyecto."
        )


def formatear_timestamp(timestamp_iso):
    """
    Convierte un timestamp ISO 8601 a formato legible en hora de Venezuela (UTC-4).
    
    Args:
        timestamp_iso: String con timestamp en formato ISO (ej: "2024-01-15T14:30:45.123Z")
    
    Returns:
        String formateado como "15/01/2024 14:30:45" (hora Venezuela) o el timestamp original si hay error
    """
    try:
        # Parsear el timestamp ISO (normalmente está en UTC)
        if timestamp_iso.endswith('Z'):
            timestamp_iso = timestamp_iso[:-1] + '+00:00'
        
        dt = datetime.fromisoformat(timestamp_iso.replace('Z', '+00:00'))
        
        # Convertir a zona horaria de Venezuela (UTC-4)
        # Venezuela está 4 horas atrás de UTC
        venezuela_offset = timedelta(hours=-4)
        venezuela_tz = timezone(venezuela_offset)
        dt_venezuela = dt.astimezone(venezuela_tz)
        
        # Formatear a DD/MM/AAAA HH:MM:SS
        return dt_venezuela.strftime("%d/%m/%Y %H:%M:%S")
    except Exception as e:
        print(f"   ⚠️ Error formateando fecha '{timestamp_iso}': {e}")
        return timestamp_iso


def cargar_procesados() -> set[str]:
    """Carga el conjunto de archivos ya procesados desde el archivo de tracking."""
    if not os.path.exists(PROCESSED_FILE):
        return set()
    
    with open(PROCESSED_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())


def guardar_procesado(nombre: str):
    """Registra un archivo como procesado en el archivo de tracking."""
    with open(PROCESSED_FILE, "a") as f:
        f.write(f"{nombre}\n")


def eliminar_duplicados_sheet(worksheet, confirmar: bool = True) -> int:
    """
    Elimina filas duplicadas del worksheet basándose en ID Sesión, Fecha y Hora, y Mensaje.
    
    Args:
        worksheet: Worksheet de gspread
        confirmar: Si es True, pide confirmación antes de eliminar
    
    Returns:
        Número de duplicados eliminados
    """
    print("\n🔍 Buscando duplicados en el Sheet...")
    
    try:
        # Obtener todas las filas (incluyendo encabezado)
        todas_las_filas = worksheet.get_all_values()
        
        if len(todas_las_filas) <= 1:
            print("   ℹ️ No hay datos para verificar (solo encabezado o vacío)")
            return 0
        
        # Encabezado (fila 1)
        encabezado = todas_las_filas[0]
        
        # Datos (desde fila 2 en adelante)
        filas_datos = todas_las_filas[1:]
        
        # Identificar duplicados usando (ID Sesión, Fecha, Mensaje) como clave única
        vistos = set()
        indices_duplicados = []
        
        for idx, fila in enumerate(filas_datos):
            # Crear una tupla con los campos clave (índices 0, 1, 3)
            if len(fila) >= 4:
                clave = (fila[0], fila[1], fila[3])  # (ID Sesión, Fecha, Mensaje)
                
                if clave in vistos:
                    # Duplicado encontrado (índice + 2 porque las filas en Sheets empiezan en 1 y hay encabezado)
                    indices_duplicados.append(idx + 2)
                else:
                    vistos.add(clave)
        
        if not indices_duplicados:
            print("   ✅ No se encontraron duplicados")
            return 0
        
        print(f"   ⚠️ Se encontraron {len(indices_duplicados)} filas duplicadas")
        
        if confirmar:
            respuesta = input(f"   ¿Deseas eliminar {len(indices_duplicados)} duplicados? (s/n): ")
            if respuesta.lower() != 's':
                print("   ❌ Operación cancelada")
                return 0
        
        # Eliminar duplicados (de abajo hacia arriba para no afectar los índices)
        print("   🗑️ Eliminando duplicados...")
        for indice in sorted(indices_duplicados, reverse=True):
            worksheet.delete_rows(indice)
        
        print(f"   ✅ Se eliminaron {len(indices_duplicados)} filas duplicadas")
        return len(indices_duplicados)
    
    except Exception as e:
        print(f"   ❌ Error eliminando duplicados: {e}")
        return 0


def obtener_o_crear_spreadsheet(gc, nombre_sheet: str):
    """
    Obtiene un spreadsheet existente o crea uno nuevo en la carpeta de Drive.
    
    Args:
        gc: Cliente autorizado de gspread
        nombre_sheet: Nombre del spreadsheet
    
    Returns:
        Objeto Spreadsheet de gspread
    """
    try:
        # Intentar abrir spreadsheet existente
        sh = gc.open(nombre_sheet)
        print(f"   📂 Archivo existente encontrado: {nombre_sheet}")
        return sh
    except gspread.SpreadsheetNotFound:
        # Crear nuevo spreadsheet en la carpeta especificada
        print(f"   ✨ Creando nuevo archivo en la carpeta {DRIVE_FOLDER_ID}...")
        try:
            sh = gc.create(nombre_sheet, folder_id=DRIVE_FOLDER_ID)
            sh.share(EMAIL_ADMIN, perm_type='user', role='writer')
            
            # Configurar encabezados
            sh.sheet1.append_row([
                "ID Sesión",
                "Fecha y Hora",
                "Autor",
                "Mensaje",
                "Archivo Log"
            ])
            
            print(f"   ✅ Spreadsheet creado y compartido con {EMAIL_ADMIN}")
            return sh
        except Exception as create_error:
            print(f"   ❌ Error creando archivo en carpeta: {create_error}")
            print("   Asegúrate de haber compartido la CARPETA con el robot.")
            raise


def procesar_log_line(line: str, blob_name: str) -> list | None:
    """
    Procesa una línea de log y extrae la información relevante.
    
    Args:
        line: Línea de texto del archivo de log
        blob_name: Nombre del archivo blob de origen
    
    Returns:
        Lista con [session_id, timestamp_formateado, autor, mensaje, archivo] o None
    """
    if not line.strip():
        return None
    
    try:
        log = json.loads(line)
        
        # Extraer labels (session ID)
        labels = log.get('labels', {}) or log.get('resource', {}).get('labels', {})
        session_id = labels.get('session_id', 'N/A')
        
        # Extraer y formatear timestamp
        timestamp_raw = log.get('timestamp', '')
        timestamp_formateado = formatear_timestamp(timestamp_raw) if timestamp_raw else 'N/A'
        
        # Extraer payload
        payload = log.get('jsonPayload', {})
        
        autor = ""
        mensaje = ""
        
        # Detectar si es mensaje del usuario
        if 'queryInput' in payload:
            autor = "Usuario"
            mensaje = payload['queryInput'].get('text', {}).get('text', '')
        
        # Detectar si es respuesta del bot
        elif 'queryResult' in payload:
            msgs = payload['queryResult'].get('responseMessages', [])
            textos = []
            for m in msgs:
                if 'text' in m:
                    text_content = m.get('text', {}).get('text', [])
                    if text_content:
                        textos.append(text_content[0])
            
            mensaje = " ".join(textos)
            if mensaje:
                autor = "Bot"
        
        # Solo retornar si hay autor y mensaje
        if autor and mensaje:
            return [session_id, timestamp_formateado, autor, mensaje, blob_name]
        
        return None
    
    except json.JSONDecodeError:
        return None
    except Exception as e:
        print(f"   ⚠️ Error procesando línea: {e}")
        return None


def procesar_blob(blob, gc, archivos_procesados: set[str]) -> bool:
    """
    Procesa un blob de Cloud Storage y guarda los datos en Google Sheets.
    
    Args:
        blob: Objeto blob de Cloud Storage
        gc: Cliente autorizado de gspread
        archivos_procesados: Set de archivos ya procesados
    
    Returns:
        True si se procesó exitosamente, False en caso contrario
    """
    if blob.name in archivos_procesados:
        return False
    
    print(f"⚡ Procesando log: {blob.name}")
    
    try:
        # Obtener o crear spreadsheet
        nombre_sheet = f"Historial - {BUCKET_NAME}"
        sh = obtener_o_crear_spreadsheet(gc, nombre_sheet)
        worksheet = sh.sheet1
        
        # Descargar y procesar contenido
        content = blob.download_as_text()
        lines = content.splitlines()
        
        # Procesar cada línea
        filas = []
        for line in lines:
            fila = procesar_log_line(line, blob.name)
            if fila:
                filas.append(fila)
        
        # Guardar en Google Sheets
        if filas:
            worksheet.append_rows(filas)
            print(f"   ✅ Guardadas {len(filas)} filas nuevas.")
        else:
            print(f"   ℹ️ No se encontraron mensajes válidos en el log.")
        
        # Marcar como procesado
        guardar_procesado(blob.name)
        return True
    
    except Exception as e:
        print(f"   ❌ Error procesando blob {blob.name}: {e}")
        return False


def ciclo_vigilancia(storage_client, gc):
    """
    Ejecuta un ciclo de vigilancia completo.
    
    Args:
        storage_client: Cliente de Google Cloud Storage
        gc: Cliente autorizado de gspread
    """
    print("👀 Buscando archivos nuevos...")
    
    try:
        bucket = storage_client.bucket(BUCKET_NAME)
        blobs = list(bucket.list_blobs())
        archivos_procesados = cargar_procesados()
        
        nuevos = 0
        for blob in blobs:
            if procesar_blob(blob, gc, archivos_procesados):
                nuevos += 1
                archivos_procesados.add(blob.name)
        
        if nuevos == 0:
            print("💤 No hay archivos nuevos que procesar.")
        else:
            print(f"✅ Se procesaron {nuevos} archivo(s) nuevo(s).")
    
    except Exception as e:
        print(f"❌ Error en el ciclo de vigilancia: {e}")
        raise


def main():
    """Función principal del robot vigilante."""
    print("=" * 60)
    print("🤖 Robot Vigilante v3.0 - Iniciado")
    print("=" * 60)
    
    try:
        # Validar configuración
        validar_configuracion()
        print("✅ Configuración validada correctamente")
        
        # Inicializar clientes de Google Cloud
        creds = Credentials.from_service_account_file(
            CREDENTIALS_FILE, 
            scopes=SCOPES
        )
        gc = gspread.authorize(creds)
        storage_client = storage.Client(credentials=creds)
        
        print("✅ Conectado a Google Cloud y Drive")
        print(f"📊 Bucket: {BUCKET_NAME}")
        print(f"📧 Admin: {EMAIL_ADMIN}")
        print(f"📁 Carpeta Drive: {DRIVE_FOLDER_ID}")
        print(f"⏰ Intervalo de polling: {POLLING_INTERVAL_HOURS} hora(s)")
        print("=" * 60)
        
        # NUEVA FUNCIONALIDAD: Opción para limpiar duplicados (solo en modo interactivo)
        # Verificar si estamos en modo interactivo (terminal) o no (Docker daemon)
        import sys
        es_interactivo = sys.stdin.isatty() and os.getenv("SKIP_CLEANUP_PROMPT", "false").lower() != "true"
        
        if es_interactivo:
            print("\n🔧 HERRAMIENTAS DE MANTENIMIENTO")
            print("-" * 60)
            try:
                respuesta = input("¿Deseas buscar y eliminar duplicados en el Sheet? (s/n): ")
                if respuesta.lower() == 's':
                    try:
                        nombre_sheet = f"Historial - {BUCKET_NAME}"
                        sh = gc.open(nombre_sheet)
                        worksheet = sh.sheet1
                        eliminar_duplicados_sheet(worksheet, confirmar=True)
                    except gspread.SpreadsheetNotFound:
                        print(f"   ℹ️ No se encontró el Sheet '{nombre_sheet}'")
                    except Exception as e:
                        print(f"   ⚠️ Error durante limpieza: {e}")
            except EOFError:
                print("   ℹ️ Modo no-interactivo detectado, saltando limpieza de duplicados")
            print("-" * 60)
        else:
            print("\n⚙️  MODO AUTOMÁTICO (Docker/Background)")
            print("   Saltando herramientas interactivas...")
            print("-" * 60)
        
        # Ciclo principal de vigilancia
        while True:
            try:
                timestamp_inicio = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                print(f"\n🔄 Iniciando ciclo de vigilancia - {timestamp_inicio}")
                
                ciclo_vigilancia(storage_client, gc)
                
                # Calcular tiempo de espera
                segundos_espera = POLLING_INTERVAL_HOURS * 3600
                horas = segundos_espera // 3600
                minutos = (segundos_espera % 3600) // 60
                
                proxima_ejecucion = datetime.now()
                proxima_ejecucion = datetime.fromtimestamp(
                    proxima_ejecucion.timestamp() + segundos_espera
                )
                
                print(f"\n💤 Próximo ciclo en {horas}h {minutos}m")
                print(f"📅 Próxima ejecución: {proxima_ejecucion.strftime('%d/%m/%Y %H:%M:%S')}")
                print("-" * 60)
                
                time.sleep(segundos_espera)
            
            except KeyboardInterrupt:
                print("\n\n⚠️ Interrupción detectada. Deteniendo el robot...")
                break
            
            except Exception as e:
                print(f"\n❌ Error en el ciclo principal: {e}")
                print("⏳ Reintentando en 5 minutos...")
                time.sleep(300)  # Esperar 5 minutos antes de reintentar
    
    except Exception as e:
        print(f"\n❌ Error crítico de inicialización: {e}")
        print("💡 Verifica tu configuración en el archivo .env")
        return 1
    
    print("\n👋 Robot Vigilante detenido")
    return 0


if __name__ == "__main__":
    exit(main())
