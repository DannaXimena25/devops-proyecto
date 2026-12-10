import sys
from datetime import datetime


def generar_reporte():
    """Genera un reporte del estado de la app"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print("=" * 50)
    print("📊 REPORTE DE LA APLICACIÓN")
    print("=" * 50)
    print(f"Fecha/Hora: {timestamp}")
    print("Status: ✅ Funcionando normalmente")
    print("Versión: 1.0")
    print("=" * 50)


def cleanup_old_data():
    """Limpia datos antiguos (simulado)"""
    print("🧹 Iniciando limpieza de datos antiguos...")
    print("✅ Limpieza completada")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python admin_tasks.py [reporte|cleanup]")
        sys.exit(1)

    comando = sys.argv[1]

    if comando == "reporte":
        generar_reporte()
    elif comando == "cleanup":
        cleanup_old_data()
    else:
        print(f"❌ Comando desconocido: {comando}")
        sys.exit(1)
