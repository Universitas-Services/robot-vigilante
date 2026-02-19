import os
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# Cargar configuración
load_dotenv()

CREDENTIALS_FILE = os.getenv("CREDENTIALS_FILE", "credenciales.json")
BUCKET_NAME = os.getenv("BUCKET_NAME")
SHEET_NAME = os.getenv("SHEET_NAME")
DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID")
EMAIL_ADMIN = os.getenv("EMAIL_ADMIN")
PROCESSED_FILE = "procesados.txt"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def migrar():
    print("🚀 Iniciando migración de estado local a la nube...")
    
    # 1. Leer archivo local
    if not os.path.exists(PROCESSED_FILE):
        print("❌ No se encontró procesados.txt local. Nada que migrar.")
        return

    with open(PROCESSED_FILE, "r") as f:
        archivos = [line.strip() for line in f if line.strip()]
    
    print(f"📦 Se encontraron {len(archivos)} archivos en el registro local.")
    
    if not archivos:
        print("⚠️ El archivo está vacío.")
        return

    # 2. Conectar a Google Sheets
    try:
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
        gc = gspread.authorize(creds)
        
        nombre_sheet = SHEET_NAME if SHEET_NAME else f"Historial - {BUCKET_NAME}"
        
        try:
            sh = gc.open(nombre_sheet)
            print(f"✅ Spreadsheet encontrado: {nombre_sheet}")
        except gspread.SpreadsheetNotFound:
            print(f"⚠️ No se encontró el Spreadsheet principal. Creándolo...")
            sh = gc.create(nombre_sheet, folder_id=DRIVE_FOLDER_ID)
            sh.share(EMAIL_ADMIN, perm_type='user', role='writer')

        # 3. Buscar o crear hoja de Admin
        nombre_hoja_admin = "Admin_Procesados"
        try:
            worksheet = sh.worksheet(nombre_hoja_admin)
            print(f"✅ Hoja '{nombre_hoja_admin}' ya existe.")
        except gspread.WorksheetNotFound:
            print(f"✨ Creando hoja '{nombre_hoja_admin}'...")
            worksheet = sh.add_worksheet(title=nombre_hoja_admin, rows=1000, cols=2)
            worksheet.append_row(["Archivo Procesado", "Fecha Migración"])
            
        # 4. Leer lo que ya hay en la nube para no duplicar
        existentes = set(worksheet.col_values(1))
        
        nuevos = []
        import datetime
        fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        for archivo in archivos:
            if archivo not in existentes:
                nuevos.append([archivo, f"{fecha} (Migrado)"])
        
        if nuevos:
            print(f"📤 Subiendo {len(nuevos)} registros nuevos...")
            worksheet.append_rows(nuevos)
            print("✅ Migración completada con éxito.")
        else:
            print("✅ Todos los archivos locales ya estaban en la nube.")

    except Exception as e:
        print(f"❌ Error durante la migración: {e}")

if __name__ == "__main__":
    migrar()
