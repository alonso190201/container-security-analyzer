# 🔒 Analizador de Seguridad de Contenedores Docker

Una herramienta web completa para analizar la seguridad de tus contenedores Docker.

[![CI/CD Pipeline](https://github.com/TU_USUARIO/TU_REPOSITORIO/actions/workflows/ci.yml/badge.svg)](https://github.com/TU_USUARIO/TU_REPOSITORIO/actions)

## ✨ Características

### Análisis de Seguridad
- **Puntuación de seguridad**: Evaluación numérica de 0 a 100
- **Nivel de riesgo**: SAFE, LOW, MEDIUM, HIGH
- **10 verificaciones de seguridad**:
  1. Usuario no root
  2. Modo privilegiado desactivado
  3. Detección de secretos en variables de entorno
  4. Exposición de puertos de alto riesgo
  5. Sistema de archivos de solo lectura
  6. Capacidades de Linux peligrosas
  7. Healthcheck configurado
  8. Política de reinicio adecuada
  9. Montajes de volúmenes sensibles
  10. Modo de red seguro

### Modo Demo
- Funciona sin Docker instalado
- Contenedores de ejemplo con diferentes niveles de seguridad
- Ideal para aprender y probar la herramienta

### Detección de Secretos
- API Keys y Tokens
- Contraseñas
- Claves privadas RSA
- Credenciales AWS
- Tokens GitHub
- JWT Tokens
- URLs de bases de datos con credenciales

### CI/CD con GitHub Actions
- Pruebas automáticas en cada push
- Escaneo de seguridad con Trivy
- Listo para desplegar en Render, Fly.io, Heroku y más

## 🚀 Inicio Rápido

### Opción 1: Ejecutar Localmente con Python

```bash
# Clona el repositorio
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
cd TU_REPOSITORIO

# Instala dependencias
pip install -r requirements.txt

# Ejecuta la aplicación
python app.py
```

Abre tu navegador en: http://127.0.0.1:5000

### Opción 2: Ejecutar con Docker Compose

```bash
docker-compose up -d --build
```

La aplicación estará disponible en: http://localhost:5000

### Opción 3: Desplegar en la Nube

Consulta [DESPLIEGUE_GITHUB.md](DESPLIEGUE_GITHUB.md) para instrucciones detalladas de despliegue en GitHub, Render, Fly.io y más.

## 📊 Cómo Usar

1. La aplicación mostrará la lista de tus contenedores Docker (o contenedores de demo)
2. Haz clic en cualquier contenedor para ver su análisis de seguridad
3. Revisa la puntuación y los hallazgos
4. Lee las **explicaciones detalladas** (📚) para entender cada riesgo
5. Sigue las **recomendaciones** (💡) para mejorar la seguridad

## 🛡️ Verificaciones de Seguridad Detalladas

| Verificación | Severidad | Descripción |
|--------------|-----------|-------------|
| Usuario no Root | HIGH | Asegura que el contenedor no se ejecute como root |
| Modo Privilegiado | CRITICAL | Verifica que el modo privilegiado esté desactivado |
| Detección de Secretos | CRITICAL | Busca secretos en variables de entorno |
| Exposición de Puertos | HIGH | Evita la exposición de puertos sensibles |
| Sistema de Archivos Solo Lectura | MEDIUM | Recomienda sistema de archivos de solo lectura |
| Capacidades de Linux | HIGH | Verifica que capacidades peligrosas estén eliminadas |
| Healthcheck | LOW | Asegura que haya un healthcheck configurado |
| Política de Reinicio | LOW | Verifica política de reinicio adecuada |
| Montajes de Volúmenes | CRITICAL | Evita montajes de rutas sensibles del host |
| Modo de Red | HIGH | Evita el modo de red host |

## 📁 Estructura del Proyecto

```
analizador/
├── app.py                      # Aplicación Flask principal
├── security_analyzer.py        # Motor de análisis de seguridad
├── requirements.txt            # Dependencias
├── Dockerfile                  # Para containerizar la app
├── docker-compose.yml          # Para ejecutar con Docker
├── .gitignore                  # Archivos a ignorar en Git
├── .dockerignore               # Archivos a ignorar en Docker
├── README.md                   # Este archivo
├── COMO_FUNCIONA.md            # Guía detallada de cómo funciona
├── DESPLIEGUE_GITHUB.md       # Instrucciones de despliegue
├── .github/
│   └── workflows/
│       └── ci.yml              # Workflow de GitHub Actions
├── templates/
│   └── index.html             # Interfaz web
└── static/
    ├── css/
    │   └── style.css          # Estilos
    └── js/
        └── main.js            # Lógica frontend
```

## 🔌 API Endpoints

- `GET /` - Interfaz web
- `GET /api/containers` - Lista todos los contenedores
- `GET /api/containers/<id>/security` - Análisis de seguridad completo

## 🚀 Despliegue en GitHub

### Configurar el Repositorio

1. Crea un repositorio en GitHub
2. Inicializa Git y sube tu código:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/TU_USUARIO/TU_REPOSITORIO.git
   git branch -M main
   git push -u origin main
   ```

### GitHub Actions

El workflow ya está configurado en `.github/workflows/ci.yml` y hace:
- ✅ Pruebas automáticas
- ✅ Linting con flake8
- ✅ Escaneo de seguridad con Trivy
- ✅ Listo para añadir despliegue

Consulta [DESPLIEGUE_GITHUB.md](DESPLIEGUE_GITHUB.md) para más detalles.

## 📚 Documentación Adicional

- **[COMO_FUNCIONA.md](COMO_FUNCIONA.md)** - Guía completa de cómo funciona cada verificación
- **[DESPLIEGUE_GITHUB.md](DESPLIEGUE_GITHUB.md)** - Instrucciones de despliegue en GitHub y plataformas cloud

## ⚠️ Notas

- Esta es una herramienta de desarrollo. No usar en producción sin las debidas precauciones
- Si Docker no está disponible, la aplicación usa automáticamente el modo demo
- Las recomendaciones son guías generales; adapta según tus necesidades específicas

## 📝 Licencia

Proyecto educativo y de código abierto.
