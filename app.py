import signal
import sys
import time

# Variable para controlar si se debe detener
app_running = True

def graceful_shutdown(signum, frame):
    """
    Se ejecuta cuando Kubernetes envía SIGTERM (kill -TERM)
    o cuando presionas Ctrl+C en desarrollo
    """
    global app_running
    print("\n⏹️  Señal de cierre recibida. Cerrando app limpiamente...")
    app_running = False

# Registra la función para escuchar SIGTERM
signal.signal(signal.SIGTERM, graceful_shutdown)
# También escucha Ctrl+C (SIGINT) en desarrollo
signal.signal(signal.SIGINT, graceful_shutdown)


def saludo(nombre):
    return f"Buenas tardes, {nombre}!"


def despedida(nombre):
    return f"Adiós, {nombre}!"


if __name__ == "__main__":
    print("🚀 App iniciada. Presiona Ctrl+C para detener...")

    # Ejecuta las funciones principales
    print(saludo("DevOps"))
    print(saludo("Mundo"))
    print(despedida("DevOps"))

    # Mantiene la app corriendo (simula un servidor)
    print("\n📱 App en espera (escuchando señales)...")
    try:
        while app_running:
            time.sleep(1)  # Duerme 1 segundo y verifica si debe detenerse
    except KeyboardInterrupt:
        pass

    print("✅ App finalizada correctamente")