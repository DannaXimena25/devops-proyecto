## Lab S38 – Template de Postmortem y Análisis de Incidentes

> *Duración:* 60 minutos · *Objetivo:* Gestionar incidentes y aprender de fallos

### Ejercicio 4: Simulación - Incidente en devops-app

*Contexto:* Hoy a las 14:15, el dashboard de Grafana muestra que la disponibilidad bajó a 85%. Los usuarios reportan errores 500. Comenzamos el proceso de incident response.

#### Paso 4.1: Documento de Incidente EN VIVO

Mientras ocurre (simulado), mantén este documento abierto:

markdown

# INCIDENTE: Error 500 en devops-app - EN VIVO

## Estado ACTUAL

Hora: 14:15 UTC
Estado: 🔴 ACTIVO
Disponibilidad: 85% (SLO: 99.9%)
Error Budget impactado: 14.9 minutos
Usuarios afectados: 500+

## MTTR (Mean Time To Recover)

Inicio: 14:15
Tiempo transcurrido: 20 minutos
Estado: Investigando

## Acciones inmediatas en progreso

- [ ]  Incident Commander designado: Maria (DevOps lead)
- [ ]  Comprobar eventos en Kubernetes
- [ ]  Revisar logs de la aplicación
- [ ]  Evaluar rollback vs Fix forward

#### Paso 4.2: Timeline de Incidente

Registra eventos conforme suceden:

markdown

# Timeline del Incidente


| Hora UTC | Evento                                           | Responsable  | Estado            |
| -------- | ------------------------------------------------ | ------------ | ----------------- |
| 14:15    | Alerta Grafana: Disponibilidad < 90%             | AlertManager | 🔔 Detectado      |
| 14:16    | IC revisa dashboard de Prometheus                | Maria        | 🔍 Investigación |
| 14:17    | Revisa últimos 3 events de deploy               | Maria        | 🔍 En progreso    |
| 14:18    | Encuentra que v2.3.1 se deployó hace 2 min      | Maria        | 📌 Causa probable |
| 14:19    | Inicia rollback con`kubectl rollout undo`        | Carlos       | ⏮️ Acción      |
| 14:21    | Rollback completado, pod reiniciando             | Carlos       | ⌛ Verificación  |
| 14:22    | Verifica Prometheus: disponibilidad sube a 99.5% | Maria        | ✅ Verificado     |
| 14:24    | Incidente resuelto, comunicado a Slack           | Maria        | ✅ CERRADO        |

Duración total: 9 minutos

### Ejercicio 5: Postmortem Blameless Completo

*Después de que se resuelve el incidente (dentro de 48 horas), escribe el postmortem:*

markdown

# POSTMORTEM: Deploy v2.3.1 causó Error 500

**Fecha:** 25 Septiembre 2026
**Duración:** 9 minutos (14:15 - 14:24 UTC)
**Impacto:** 500+ usuarios. API no respondía. Disponibilidad cayó a 85%.
**SLO impacto:** 9 minutos consumidos del error budget (disponibilidad 99.9%)
**Crítico?** No — aún bajo el SLO, pero se acerca

---

## Resumen Ejecutivo

A las 14:15, se deployó la versión v2.3.1 en producción. El nuevo código tenía un bug en la validación de inputs que causaba que 15% de los requests retornaran Error 500. El incidente fue detectado automáticamente por la alerta de Grafana. Se inició un rollback manual que completó en 6 minutos. El servicio se recuperó a 14:24.

**Lecciones aprendidas:**

1. No ejecutamos tests de carga antes de deploy a producción
2. No tenemos rollback automático: requiere intervención manual (tarda minutos)
3. No tenemos canary deployment: todo el tráfico va a la versión nueva sin validación

---

## Timeline Detallado


| Hora     | Actor         | Acción                                                        | Duración acumulada |
| -------- | ------------- | -------------------------------------------------------------- | ------------------- |
| 14:15:00 | Pipeline CI   | Deploy v2.3.1 en 1 réplica (Blue-Green)                       | 0:00                |
| 14:15:30 | Health check  | 1er pod pasa health check                                      | 0:30                |
| 14:15:45 | Load Balancer | Comienza a enviar tráfico a pod nuevo                         | 0:45                |
| 14:16:00 | Sistema       | 1 de cada 7 requests → Error 500                              | 1:45                |
| 14:16:15 | AlertManager  | Dispara alerta: "Error rate > 5%"                              | 2:00                |
| 14:16:20 | Grafana       | Ping a Slack: Alerta crítica                                  | 2:05                |
| 14:16:30 | Maria (IC)    | Recibe ping, abre Prometheus                                   | 2:15                |
| 14:17:00 | Maria         | Identifica tasa de error al 14%                                | 2:45                |
| 14:17:30 | Maria         | Encuentra que v2.3.1 deployó hace 2 min                       | 3:15                |
| 14:18:00 | Carlos (SRE)  | Inicia:`kubectl rollout undo deployment/devops-app -n staging` | 3:45                |
| 14:18:30 | Kubernetes    | Rolling back: termina pods nuevos                              | 4:15                |
| 14:19:00 | Kubernetes    | Lanza pods v2.3.0 anteriores                                   | 4:45                |
| 14:19:30 | Kubernetes    | Nuevos pods en estado Running                                  | 5:15                |
| 14:20:00 | Load Balancer | Redirige tráfico a v2.3.0                                     | 5:45                |
| 14:21:00 | Maria         | Verifica Prometheus: Error rate = 0%                           | 6:45                |
| 14:21:30 | Maria         | Verifica disponibilidad: 99.5% ✅                              | 7:15                |
| 14:22:00 | Maria         | Publica en Slack: "Resuelto - rollback completado"             | 7:45                |
| 14:24:00 | Fin           | Incidente clasificado como CERRADO                             | 9:00                |

---

## Análisis de Causa Raíz (5 Whys)

**El servicio retornó Error 500 en la v2.3.1**

**¿Por qué?** Porque el nuevo código tenía un bug en la validación de inputs.

**¿Por qué no detectamos el bug?** Porque el pipeline de testing no ejecuta tests de carga que reproduzcan este patrón.

**¿Por qué no ejecutamos tests de carga?** Porque no fueron configurados en el pipeline — no es obligatorio.

**¿Por qué no es obligatorio en el pipeline?** Porque no había un requerimiento de QA para todos los deployments a staging.

**¿Por qué no existe ese requerimiento?** Porque no hay un estándar de calidad formal en nuestro ciclo de deploy.

**→ CAUSA RAÍZ: Falta de estándar de testing en el pipeline CI/CD**

---

## Acciones Correctivas

Estos cambios evitarán que esto vuelva a ocurrir:


| Acción Correctiva                                   | Tipo       | Responsable | Fecha límite | Prioridad |
| ---------------------------------------------------- | ---------- | ----------- | ------------- | --------- |
| Agregar tests de carga al pipeline CI                | Preventiva | @QA Team    | 2026-10-02    | P1        |
| Configurar canary deployment (5% tráfico inicial)   | Preventiva | @DevOps     | 2026-10-05    | P1        |
| Implementar rollback automático si error rate > 10% | Preventiva | @DevOps     | 2026-10-15    | P2        |
| Revisar todos los tests unitarios de validación     | Correctiva | @Dev Lead   | 2026-10-01    | P1        |
| Documentar criterios de QA before-deploy checklist   | Preventiva | @QA Lead    | 2026-10-03    | P2        |

---

## Lo que funcionó bien

✅ **Alerta automática en Grafana**

- Se detectó el problema en 1-2 minutos
- Sin alerta, el impacto hubiera sido horas

✅ **Rollback rápido con Kubernetes**

- kubectl rollout undo completó en 6 minutos
- Sin Kubernetes, hubiera requerido redeploy de VMs (2+ horas)

✅ **Incident Commander designado**

- Maria coordinó clara y rápidamente
- Las acciones fueron decisivas sin pánico

---

## Lo que podría mejorar

⚠️ **Tiempo de detection a resolution: 9 minutos**

- Objetivo: < 5 minutos (con rollback automático: 1-2 minutos)
- Acción: Implementar rollback automático por error rate

⚠️ **No tenemos canary deployment**

- Hoy: 100% del tráfico a la versión nueva sin validación
- Mejor: Enviar 5% tráfico primero, esperar 5 min, luego 100%

⚠️ **No hay tests de carga en pipeline**

- Este bug hubiera sido detectado en staging antes de prod
- Acción: Agregar load tests al PR validation

⚠️ **Communication delay de 2 minutos**

- Pasaron 2 minutos entre detección y que el IC lo supiera
- Acción: Enviar PagerDuty además de Slack para alertas P1

---

## Métricas post-incidente

**Before (antes de acciones correctivas):**

- MTTR (Mean Time To Recover): 9 minutos
- Error Budget consumido por deploy: 0.2% promedio
- Rollback: 100% manual

**After (después de acciones correctivas):**

- MTTR objetivo: < 2 minutos (rollback automático)
- Error Budget consumido por deploy: < 0.05% (canary)
- Rollback: 100% automático por SLI

---

## Próximos pasos

- [ ]  Revisar este postmortem en reunión de equipo (30 min)
- [ ]  Priorizar acciones correctivas P1 (esta semana)
- [ ]  Implementar canary deployment (próxima semana)
- [ ]  Re-evaluar SLO en la siguiente incident review (30 Oct)

### Ejercicio 6: Escribir tu propio postmortem

*Tu turno:* Escribe un postmortem simulado para la aplicación devops-app.

Escenario: "Hoy a las 10:00, la memoria de los pods devops-app comenzó a crecer lentamente. A las 11:30 el pod consumía 100% de su límite y fue terminado. Kubernetes creó uno nuevo. Los usuarios experimentaron 2 minutos de latencia alta mientras el nuevo pod arrancaba."

# POSTMORTEM: OOM (Out of Memory) en devops-app

**Fecha:** 30/11/2026
**Duración:** 95 minutos (10:00 - 11:35)
**Impacto:** Pods de `devops-app` alcanzaron el 100% de su límite de memoria y se reiniciaron; alrededor de 2 minutos de latencia alta mientras arrancaba el pod nuevo.
**SLO impacto:** 2 minutos

## Resumen Ejecutivo

Entre las 10:00 y las 11:30, el consumo de memoria de un pod de `devops-app` subió poco a poco hasta llegar al tope de su límite y ser terminado por falta de memoria (OOM). Kubernetes levantó un pod de reemplazo y el servicio volvió a estabilizarse alrededor de las 11:35, dejando unos 2 minutos de respuesta lenta mientras terminaba de arrancar.

## 1. Timeline (10:00 - 11:35)


| Hora  | Evento                                                                           |
| ----- | -------------------------------------------------------------------------------- |
| 10:00 | Empieza a subir gradualmente el uso de memoria en un pod de`devops-app`          |
| 10:45 | El consumo sigue subiendo sin bajar en las gráficas de monitoreo                |
| 11:15 | La memoria se acerca al límite configurado del contenedor                       |
| 11:30 | El pod llega al 100% de su límite de memoria y es terminado                     |
| 11:31 | Kubernetes crea un pod nuevo y comienza a arrancar                               |
| 11:33 | Usuarios notan unos 2 minutos de latencia alta mientras el pod nuevo queda listo |
| 11:35 | El pod nuevo pasa a estado`Running` y la respuesta vuelve a la normalidad        |

## 2. Causa Raíz (5 Whys)

1. **¿Por qué se afectó el servicio con latencia alta?** Porque el pod se reinició por falta de memoria y tardó cerca de 2 minutos en quedar listo.
2. **¿Por qué terminó el pod por falta de memoria?** Porque su consumo creció de forma constante hasta alcanzar el 100% del límite asignado.
3. **¿Por qué creció la memoria sin liberarse?** Porque quedó retenida en memoria durante la ejecución sin que se limpiara o limitara a tiempo.
4. **¿Por qué no se detectó antes de llegar al límite?** Porque no había una alerta temprana cuando el consumo superara por ejemplo, el 80% de la memoria.
5. **¿Por qué no existía esa alerta ni pruebas de carga prolongada?** Porque faltaba afinar los umbrales de alerta y probar el comportamiento de memoria bajo carga continua antes de liberar cambios.

## 3. Acciones Correctivas


| Acción                                                                    | Responsable | Fecha límite |
| -------------------------------------------------------------------------- | ----------- | ------------- |
| Revisar el código y pruebas para detectar fugas o acumulación de memoria | @dev-team   | 04/12/2026    |
| Ajustar límites de memoria del deployment tras validar métricas         | @devops     | 05/12/2026    |
| Configurar alerta en Grafana/Prometheus al pasar el 80% de uso de memoria  | @devops     | 07/12/2026    |

## 4. Lo que funcionó bien

- Kubernetes detectó la caída del pod y creó uno nuevo de forma automática sin tener que intervenir a mano.
- Las gráficas de memoria ayudaron a ubicar rápido que el problema fue un crecimiento constante hasta el límite.

## 5. Lo que podría mejorar

- Detectar el crecimiento de memoria antes de que llegue al 100% para actuar a tiempo.
- Reducir el tiempo de arranque del pod nuevo para que el impacto en latencia sea menor a 2 minutos.
