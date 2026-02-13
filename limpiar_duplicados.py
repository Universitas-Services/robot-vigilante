#!/usr/bin/env python3
"""
Script para eliminar duplicados del Google Sheet.
Ejecuta este script cuando necesites limpiar registros duplicados.
"""

import os
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

BUCKET_NAME = os.getenv("BUCKET_NAME")
CREDENTIALS_FILE = os.getenv("CREDENTIALS_FILE", "credenciales.json")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]


def eliminar_duplicados():
    """Elimina filas duplicadas del Google Sheet."""
    print("=" * 60)
    print("🧹 LIMPIADOR DE DUPLICADOS - Robot Vigilante")
    print("=" * 60)
    
    try:
        # Conectar a Google
        print("🔌 Conectando a Google Sheets...")
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
        gc = gspread.authorize(creds)
        
        # Abrir el Sheet
        nombre_sheet = f"Historial - {BUCKET_NAME}"
        print(f"📂 Abriendo Sheet: {nombre_sheet}")
        sh = gc.open(nombre_sheet)
        worksheet = sh.sheet1
        
        # Obtener todas las filas
        print("📊 Obteniendo datos...")
        todas_las_filas = worksheet.get_all_values()
        
        if len(todas_las_filas) <= 1:
            print("✅ El Sheet está vacío o solo tiene encabezado. No hay nada que limpiar.")
            return
        
        # Contar total de filas
        total_filas = len(todas_las_filas) - 1  # Menos el encabezado
        print(f"📈 Total de filas de datos: {total_filas}")
        
        # Buscar duplicados
        print("\n🔍 Buscando duplicados...")
        filas_datos = todas_las_filas[1:]
        
        vistos = set()
        indices_duplicados = []
        
        for idx, fila in enumerate(filas_datos):
            if len(fila) >= 4:
                # Clave única: (ID Sesión, Fecha y Hora, Mensaje)
                clave = (fila[0], fila[1], fila[3])
                
                if clave in vistos:
                    indices_duplicados.append(idx + 2)  # +2 por encabezado y base-1
                else:
                    vistos.add(clave)
        
        # Mostrar resultados
        if not indices_duplicados:
            print("✅ ¡Excelente! No se encontraron duplicados.")
            print(f"   El Sheet tiene {total_filas} filas únicas.")
            return
        
        duplicados_count = len(indices_duplicados)
        filas_unicas = total_filas - duplicados_count
        
        print(f"\n⚠️  RESUMEN:")
        print(f"   📊 Total de filas: {total_filas}")
        print(f"   ✅ Filas únicas: {filas_unicas}")
        print(f"   🔄 Filas duplicadas: {duplicados_count}")
        print(f"   📉 Porcentaje de duplicados: {(duplicados_count/total_filas)*100:.1f}%")
        
        # Pedir confirmación
        print("\n" + "=" * 60)
        print("⚠️  ADVERTENCIA: Esta acción no se puede deshacer.")
        print("=" * 60)
        respuesta = input(f"\n¿Deseas eliminar {duplicados_count} filas duplicadas? (escribe 'SI' para confirmar): ")
        
        if respuesta.upper() != 'SI':
            print("\n❌ Operación cancelada. No se eliminó nada.")
            return
        
        # Eliminar duplicados (de abajo hacia arriba)
        print(f"\n🗑️  Eliminando {duplicados_count} filas duplicadas...")
        print("⏳ Por favor espera, esto puede tomar un momento...")
        
        for i, indice in enumerate(sorted(indices_duplicados, reverse=True), 1):
            worksheet.delete_rows(indice)
            if i % 10 == 0:  # Mostrar progreso cada 10 filas
                print(f"   Progreso: {i}/{duplicados_count} filas eliminadas...")
        
        print(f"\n✅ ¡Limpieza completada!")
        print(f"   🗑️  Se eliminaron {duplicados_count} filas duplicadas")
        print(f"   ✨ El Sheet ahora tiene {filas_unicas} filas únicas")
        
    except gspread.SpreadsheetNotFound:
        print(f"\n❌ Error: No se encontró el Sheet '{nombre_sheet}'")
        print(f"   Verifica que el nombre del bucket en .env es correcto: {BUCKET_NAME}")
    except FileNotFoundError:
        print(f"\n❌ Error: No se encontró el archivo de credenciales: {CREDENTIALS_FILE}")
        print("   Asegúrate de que el archivo existe en el directorio actual")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        print("   Verifica tu configuración y conexión a internet")


if __name__ == "__main__":
    try:
        eliminar_duplicados()
    except KeyboardInterrupt:
        print("\n\n⚠️  Operación interrumpida por el usuario")
    finally:
        print("\n" + "=" * 60)
        print("👋 Script finalizado")
        print("=" * 60)
