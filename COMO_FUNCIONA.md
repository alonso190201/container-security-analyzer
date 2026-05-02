# 📚 Cómo Funciona el Analizador de Seguridad

Esta guía explica detalladamente qué hace cada parte del analizador y por qué es importante.

---

## 🎯 ¿Qué es este analizador?

Es una herramienta que **evalúa la seguridad de tus contenedores Docker** automáticamente, identificando riesgos y explicando cómo solucionarlos.

---

## 📊 Puntuación de Seguridad

El analizador calcula una puntuación de **0 a 100** basada en 10 verificaciones:

| Rango | Nivel de Riesgo | Color |
|-------|-----------------|-------|
| 80-100 | SAFE | Verde |
| 60-79 | LOW | Naranja/Rosa |
| 40-59 | MEDIUM | Naranja/Rosa |
| 0-39 | HIGH | Rojo |

---

## 🔍 Las 10 Verificaciones de Seguridad

### 1. 👤 Usuario no Root
**¿Qué hace?** Verifica que el contenedor no se ejecute como usuario `root`.

**¿Por qué es importante?**
- Si el contenedor se ve comprometido y está ejecutándose como root, el atacante obtiene privilegios de **root en el host completo**
- El usuario root puede modificar cualquier archivo, instalar software, acceder a dispositivos, etc.

**Cómo arreglarlo:**
Agrega esto a tu Dockerfile:
```dockerfile
RUN useradd -m appuser
USER appuser
```

---

### 2. ⚠️ Modo Privilegiado
**¿Qué hace?** Verifica que el contenedor no esté en modo privilegiado.

**¿Por qué es importante?**
- El modo privilegiado le da al contenedor **todos los privilegios del kernel Linux**
- Puede acceder directamente a dispositivos hardware
- Es equivalente a ejecutar procesos sin ninguna restricción en el host

**Cómo arreglarlo:**
Nunca uses `--privileged` en producción. Si necesitas capacidades específicas, usa `--cap-add` para añadir solo las necesarias.

---

### 3. 🔐 Detección de Secretos
**¿Qué hace?** Busca secretos en las variables de entorno del contenedor.

**¿Qué busca?**
- API Keys y Tokens
- Contraseñas
- Claves privadas RSA
- Credenciales AWS
- Tokens GitHub
- JWT Tokens
- URLs de bases de datos con credenciales

**¿Por qué es importante?**
- Las variables de entorno son visibles para cualquier proceso que pueda inspeccionar el contenedor
- Pueden aparecer en logs, dumps de memoria, etc.
- Si tu repositorio es público, expones secretos al mundo

**Cómo arreglarlo:**
- Usa **Docker Secrets** para orquestadores (Swarm, Kubernetes)
- Usa un gestor de secretos como HashiCorp Vault o AWS Secrets Manager
- Monta secretos como archivos desde volúmenes

---

### 4. 🔌 Exposición de Puertos
**¿Qué hace?** Verifica que no haya puertos sensibles expuestos directamente.

**Puertos de alto riesgo:**
- 21 - FTP
- 22 - SSH
- 23 - Telnet
- 3306 - MySQL
- 5432 - PostgreSQL
- 27017 - MongoDB
- 6379 - Redis
- 1521 - Oracle
- 1433 - SQL Server

**¿Por qué es importante?**
- Estos puertos dan acceso directo a servicios sensibles
- Si están expuestos al internet, bots los escanearán constantemente
- Un ataque de fuerza bruta puede comprometer tu servicio

**Cómo arreglarlo:**
- Usa redes Docker internas para que los contenedores se comuniquen entre sí
- Solo expone los puertos de tu aplicación (HTTP/HTTPS)
- Usa un proxy inverso (Nginx, Traefik) para gestionar el tráfico

---

### 5. 📁 Sistema de Archivos de Solo Lectura
**¿Qué hace?** Verifica que el sistema de archivos del contenedor sea de solo lectura.

**¿Por qué es importante?**
- Previene que un atacante modifique archivos del contenedor
- Impide la instalación de malware
- Limita el impacto de una brecha: el atacante no puede persistir

**Cómo arreglarlo:**
```bash
docker run --read-only --tmpfs /tmp --tmpfs /run tu-imagen
```

O en Docker Compose:
```yaml
services:
  tu-servicio:
    read_only: true
    tmpfs:
      - /tmp
      - /run
```

---

### 6. ⚙️ Capacidades de Linux
**¿Qué hace?** Verifica que capacidades peligrosas estén eliminadas.

**Capacidades que revisa:**
- `CAP_SYS_ADMIN` - Casi equivalente a root
- `CAP_NET_ADMIN` - Permite modificar la red
- `CAP_SYS_PTRACE` - Permite depurar cualquier proceso

**¿Por qué es importante?**
- Las capacidades otorgan privilegios específicos sin necesidad de ser root completo
- Pero algunas son muy peligrosas si se abusan
- Un atacante con `CAP_SYS_ADMIN` puede escalar privilegios fácilmente

**Cómo arreglarlo:**
```bash
docker run --cap-drop all --cap-add CAP_NET_BIND_SERVICE tu-imagen
```
Esto elimina todas las capacidades y solo añade la necesaria.

---

### 7. ❤️ Healthcheck
**¿Qué hace?** Verifica que el contenedor tenga un healthcheck configurado.

**¿Por qué es importante?**
- Permite a Docker monitorear si tu aplicación está funcionando
- Reinicia automáticamente el contenedor si se bloquea
- Ayuda a mantener la disponibilidad del servicio

**Cómo arreglarlo:**
Agrega esto a tu Dockerfile:
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s \
  CMD curl -f http://localhost/health || exit 1
```

---

### 8. 🔄 Política de Reinicio
**¿Qué hace?** Verifica que haya una política de reinicio apropiada.

**Opciones recomendadas:**
- `on-failure` - Reinicia solo si falla
- `unless-stopped` - Reinicia siempre a menos que lo detengas manualmente

**¿Por qué es importante?**
- Asegura que tu servicio se recupere automáticamente de fallos
- Mantiene la disponibilidad después de reinicios del sistema

**Cómo arreglarlo:**
```bash
docker run --restart unless-stopped tu-imagen
```

---

### 9. 📦 Montajes de Volúmenes
**¿Qué hace?** Verifica que no haya rutas sensibles del host montadas.

**Rutas que revisa:**
- `/var/run/docker.sock` - Socket Docker (¡EL MÁS PELIGROSO!)
- `/etc` - Configuración del sistema
- `/root` - Home del usuario root
- `/home` - Homes de usuarios

**¿Por qué es importante?**
- Montar `/var/run/docker.sock` le da al contenedor **control total sobre Docker**
- Puede crear, modificar y eliminar contenedores
- Puede ejecutar contenedores nuevos con privilegios elevados
- Es equivalente a acceso root al host

**Cómo arreglarlo:**
NUNCA montes el socket Docker en producción. Si necesitas comunicarte con Docker desde un contenedor, usa la API REST con autenticación.

---

### 10. 🌐 Modo de Red
**¿Qué hace?** Verifica que el contenedor no use el modo host.

**¿Por qué es importante?**
- El modo host elimina completamente el aislamiento de red
- El contenedor comparte la pila de red del host
- Puede acceder a cualquier servicio en la red del host
- Sus puertos se exponen directamente sin NAT

**Cómo arreglarlo:**
- Usa redes bridge personalizadas
- Conecta contenedores que necesiten comunicarse a la misma red
- Nunca uses `--net=host` en producción

---

## 🛠️ Cómo Usar el Analizador

1. **Inicia Docker Desktop**
2. **Ejecuta la aplicación:**
   ```bash
   python app.py
   ```
3. **Abre en tu navegador:** http://127.0.0.1:5000
4. **Selecciona un contenedor** de la lista
5. **Lee el análisis:**
   - 📚 **Explicación** - ¿Por qué esta verificación es importante?
   - 💡 **Recomendación** - ¿Cómo arreglarlo si hay un problema?

---

## 🎓 Ejemplos de Dockerfiles Seguros

### Ejemplo Básico Seguro:
```dockerfile
FROM node:18-alpine

# Crea un usuario no root
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Establece directorio de trabajo
WORKDIR /app

# Copia package.json primero (caché de capas)
COPY package*.json ./

# Instala dependencias
RUN npm ci --only=production

# Copia código
COPY --chown=appuser:appgroup . .

# Cambia a usuario no root
USER appuser

# Healthcheck
HEALTHCHECK --interval=30s --timeout=3s \
  CMD wget --no-verbose --tries=1 --spider http://localhost:3000/health || exit 1

# Puerto
EXPOSE 3000

# Comando
CMD ["node", "server.js"]
```

### Ejecución Segura:
```bash
docker run -d \
  --name mi-app \
  --read-only \
  --tmpfs /tmp \
  --restart unless-stopped \
  --cap-drop all \
  --cap-add CAP_NET_BIND_SERVICE \
  -p 3000:3000 \
  mi-imagen
```

---

## 📚 Recursos Adicionales

- [Docker Security Best Practices](https://docs.docker.com/engine/security/)
- [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker/)
- [OWASP Docker Security](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
