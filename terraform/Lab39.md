## Lab S39 – Análisis Twelve-Factor del Proyecto

Evalúa el proyecto del curso contra cada factor. Completa la tabla:

| Factor | Descripción | ¿Implementado? | Evidencia en el proyecto |
|---|---|---|---|
| I. Codebase | Un repo, múltiples deploys | ✅ | `devops-proyecto` en GitHub |
| II. Dependencies | Dependencias declaradas | ✅ | `requirements.txt` |
| III. Config | Config en variables de entorno | ✅ | ConfigMap + Secrets en K8s |
| IV. Backing services | DB como servicio adjunto | ✅ | PostgreSQL en Docker Compose |
| V. Build/Release/Run | Etapas separadas | ✅ | CI (build) → CD staging → CD prod |
| VI. Processes | App stateless | ✅ | Los pods no guardan estado local |
| VII. Port Binding | Expone servicio por puerto | ✅ | `EXPOSE 8000` en Dockerfile |
| VIII. Concurrency | Escalar via procesos | ✅ | `replicas: 2` en Deployment |
| IX. Disposability | Arranque rápido, shutdown graceful | ⚠️ | Sin graceful shutdown explícito |
| X. Dev/Prod Parity | Dev = Prod | ✅ | Misma imagen en todos los ambientes |
| XI. Logs | Logs como streams | ✅ | stdout → kubectl logs |
| XII. Admin processes | Admin tasks como one-off | ⚠️ | No implementado explícitamente |

### Acciones de mejora para factores en ⚠️:

#### Factor IX: Disposability – Graceful Shutdown

**¿Qué es?**  
Cuando Kubernetes detiene tu app (durante deploys, updates, etc.), envía una señal especial. Tu app tiene ~30 segundos para terminar limpiamente. Sin esto, puedes perder datos.

**¿Qué problema ves ahora?**  
En `devops-proyecto/app.py` no hay código para escuchar esa señal. Si Kubernetes detiene el pod, simplemente se muere sin avisar.

---

**Tu tarea: Agrega graceful shutdown en 4 pasos**

**Paso 1: Reemplaza el contenido completo de app.py**

Archivo: `devops-proyecto/app.py`

**Reemplaza TODO el contenido** con este código:

```python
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
```

---

**Paso 2: Prueba presionando Ctrl+C**

```bash
cd devops-proyecto

# Ejecuta app.py
python app.py
```

Verás:
```
🚀 App iniciada. Presiona Ctrl+C para detener...
Buenas tardes, DevOps!
Buenas tardes, Mundo!
Adiós, DevOps!

📱 App en espera (escuchando señales)...
```

Ahora presiona **Ctrl+C** en la terminal.

Deberías ver:
```
^C
⏹️  Señal de cierre recibida. Cerrando app limpiamente...
✅ App finalizada correctamente
```

**¿Cómo verificar que funciona?**

✅ **BIEN:** 
- Presionas Ctrl+C y ves `"⏹️  Señal de cierre recibida..."`
- Luego ves `"✅ App finalizada correctamente"`

❌ **MAL:** 
- Se muere sin avisar
- No ves los mensajes de graceful shutdown

---

#### Factor XII: Admin Processes – Tareas Administrativas

**¿Qué es?**  
Tareas como "generar reportes", "limpiar datos antiguos", "hacer backups" deben ejecutarse como **procesos separados**, no dentro de la app principal.

**Tu tarea: Crea un script admin simple**

**Paso 1: Crea archivo `admin_tasks.py`**

En la misma carpeta que `app.py`:
```bash
cd devops-proyecto
touch admin_tasks.py
```

**Paso 2: Agrega el contenido**

En `admin_tasks.py`:
```python
import sys
from datetime import datetime

def generar_reporte():
    """Genera un reporte del estado de la app"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print("=" * 50)
    print(f"📊 REPORTE DE LA APLICACIÓN")
    print("=" * 50)
    print(f"Fecha/Hora: {timestamp}")
    print(f"Status: ✅ Funcionando normalmente")
    print(f"Versión: 1.0")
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
```

**Paso 3: Prueba en desarrollo**

```bash
cd devops-proyecto

# Genera un reporte
python admin_tasks.py reporte

# Ejecuta limpieza
python admin_tasks.py cleanup
```

Deberías ver outputs claros para cada comando.


**Checklist de implementación:**
- [ ] Agregué imports `signal` y `sys` a `app.py`
- [ ] Creé función `graceful_shutdown()` en `app.py`
- [ ] Registré el handler con `signal.signal()`
- [ ] Creé archivo `admin_tasks.py` con 2 comandos
- [ ] Probé `python admin_tasks.py reporte` exitosamente