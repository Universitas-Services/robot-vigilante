#!/usr/bin/env python3
"""
Script de validación de configuración para Robot Vigilante.
Verifica que todos los requisitos estén cumplidos antes del despliegue.
"""

import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Colores para output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message):
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def print_info(message):
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

def validar_archivo_env():
    """Valida que el archivo .env existe y contiene las variables necesarias."""
    print("\n" + "="*60)
    print("Validando archivo .env...")
    print("="*60)
    
    if not Path(".env").exists():
        print_error("Archivo .env no encontrado")
        print_info("Copia .env.example a .env y configura tus variables")
        return False
    
    print_success("Archivo .env encontrado")
    
    load_dotenv()
    
    variables_requeridas = {
        "BUCKET_NAME": "Nombre del bucket de Cloud Storage",
        "EMAIL_ADMIN": "Email del administrador",
        "DRIVE_FOLDER_ID": "ID de la carpeta de Google Drive"
    }
    
    todas_presentes = True
    for var, descripcion in variables_requeridas.items():
        valor = os.getenv(var)
        if not valor:
            print_error(f"{var} no está configurada ({descripcion})")
            todas_presentes = False
        else:
            print_success(f"{var}: {valor}")
    
    # Variables opcionales
    print_info(f"CREDENTIALS_FILE: {os.getenv('CREDENTIALS_FILE', 'credenciales.json')}")
    print_info(f"POLLING_INTERVAL_HOURS: {os.getenv('POLLING_INTERVAL_HOURS', '12')}")
    
    return todas_presentes

def validar_credenciales():
    """Valida que el archivo de credenciales existe y es válido JSON."""
    print("\n" + "="*60)
    print("Validando credenciales de Google Cloud...")
    print("="*60)
    
    credentials_file = os.getenv("CREDENTIALS_FILE", "credenciales.json")
    
    if not Path(credentials_file).exists():
        print_error(f"Archivo de credenciales no encontrado: {credentials_file}")
        return False
    
    print_success(f"Archivo de credenciales encontrado: {credentials_file}")
    
    try:
        with open(credentials_file, 'r') as f:
            creds = json.load(f)
        
        # Validar campos requeridos
        campos_requeridos = [
            "type",
            "project_id",
            "private_key_id",
            "private_key",
            "client_email",
            "client_id"
        ]
        
        for campo in campos_requeridos:
            if campo not in creds:
                print_error(f"Campo requerido faltante en credenciales: {campo}")
                return False
        
        print_success(f"Tipo: {creds.get('type')}")
        print_success(f"Proyecto: {creds.get('project_id')}")
        print_success(f"Email de servicio: {creds.get('client_email')}")
        
        return True
    
    except json.JSONDecodeError:
        print_error("El archivo de credenciales no es un JSON válido")
        return False
    except Exception as e:
        print_error(f"Error leyendo credenciales: {e}")
        return False

def validar_dependencias():
    """Valida que todas las dependencias están instaladas."""
    print("\n" + "="*60)
    print("Validando dependencias de Python...")
    print("="*60)
    
    dependencias = {
        "gspread": "Google Sheets API",
        "google.cloud.storage": "Google Cloud Storage",
        "google.oauth2.service_account": "Google Auth",
        "dotenv": "Python dotenv"
    }
    
    todas_instaladas = True
    for modulo, descripcion in dependencias.items():
        try:
            if modulo == "dotenv":
                __import__("dotenv")
            else:
                __import__(modulo)
            print_success(f"{descripcion}")
        except ImportError:
            print_error(f"{descripcion} no está instalada")
            todas_instaladas = False
    
    if not todas_instaladas:
        print_info("Instala las dependencias con: pip install -r requirements.txt")
    
    return todas_instaladas

def validar_gitignore():
    """Valida que el .gitignore protege archivos sensibles."""
    print("\n" + "="*60)
    print("Validando .gitignore...")
    print("="*60)
    
    if not Path(".gitignore").exists():
        print_warning(".gitignore no encontrado")
        print_info("Se recomienda crear uno para proteger archivos sensibles")
        return True
    
    with open(".gitignore", 'r') as f:
        contenido = f.read()
    
    archivos_protegidos = {
        ".env": ".env" in contenido or "*.env" in contenido,
        "credenciales.json": "credenciales.json" in contenido or "*.json" in contenido,
        "procesados.txt": "procesados.txt" in contenido
    }
    
    todo_protegido = True
    for archivo, protegido in archivos_protegidos.items():
        if protegido:
            print_success(f"{archivo} está protegido")
        else:
            print_warning(f"{archivo} NO está en .gitignore")
            todo_protegido = False
    
    return todo_protegido

def main():
    """Ejecuta todas las validaciones."""
    print("\n" + "="*60)
    print("🔍 VALIDADOR DE CONFIGURACIÓN - ROBOT VIGILANTE v3.0")
    print("="*60)
    
    resultados = {
        "Variables de entorno": validar_archivo_env(),
        "Credenciales de Google Cloud": validar_credenciales(),
        "Dependencias de Python": validar_dependencias(),
        "Protección de archivos sensibles": validar_gitignore()
    }
    
    print("\n" + "="*60)
    print("RESUMEN DE VALIDACIÓN")
    print("="*60)
    
    todo_ok = True
    for categoria, resultado in resultados.items():
        if resultado:
            print_success(f"{categoria}")
        else:
            print_error(f"{categoria}")
            todo_ok = False
    
    print("\n" + "="*60)
    if todo_ok:
        print_success("✨ ¡Configuración válida! El robot está listo para ejecutarse.")
        print_info("Ejecuta: python backend_vigilante.py")
        return 0
    else:
        print_error("⚠️  Hay problemas en la configuración. Corrígelos antes de continuar.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
