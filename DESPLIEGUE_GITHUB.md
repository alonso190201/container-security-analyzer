# 🚀 Despliegue en GitHub

Esta guía te explica cómo configurar el repositorio en GitHub y usar GitHub Actions para CI/CD.

---

## 📋 Paso 1: Crear un Repositorio en GitHub

1. Ve a [GitHub](https://github.com) y inicia sesión
2. Haz clic en el botón **"New repository"**
3. Nombra tu repositorio (ej: `container-security-analyzer`)
4. Elige **Public** o **Private** según tu preferencia
5. **NO** inicialices con README, .gitignore o LICENSE (ya los tenemos)
6. Haz clic en **"Create repository"**

---

## 🔧 Paso 2: Inicializar Git Localmente

Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
# Inicializa Git
git init

# Añade todos los archivos
git add .

# Haz el primer commit
git commit -m "Initial commit - Container Security Analyzer"

# Vincula con tu repositorio de GitHub
git remote add origin https://github.com/TU_USUARIO/TU_REPOSITORIO.git

# Sube los cambios
git branch -M main
git push -u origin main
```

⚠️ **Importante**: Reemplaza `TU_USUARIO` y `TU_REPOSITORIO` con tus datos reales.

---

## ⚙️ Paso 3: GitHub Actions ya Configurado

¡El workflow ya está listo! Se ejecutará automáticamente cuando:
- Hagas push a las ramas `main` o `master`
- Abras un Pull Request hacia esas ramas

### ¿Qué hace el workflow?

1. **Test**: Verifica que el código se importe correctamente y ejecuta linting
2. **Security Scan**: Escanea el código en busca de vulnerabilidades con Trivy
3. **Deploy**: (Listo para configurar) Despliega a producción

---

## 🌐 Paso 4: Desplegar en una Plataforma Gratuita

Aquí tienes opciones gratuitas para desplegar tu aplicación:

### Opción A: Render (Recomendado)

1. Ve a [Render.com](https://render.com) y regístrate
2. Haz clic en **"New +"** → **"Web Service"**
3. Conecta tu repositorio de GitHub
4. Configura:
   - **Name**: `container-security-analyzer`
   - **Runtime**: `Docker`
   - **Region**: Elige la más cercana
5. Haz clic en **"Create Web Service"**
6. ¡Espera a que se compile y despliegue!

### Opción B: Fly.io

1. Instala flyctl: https://fly.io/docs/getting-started/installing-flyctl/
2. Ejecuta:
   ```bash
   fly launch
   ```
3. Sigue las instrucciones
4. Despliega con:
   ```bash
   fly deploy
   ```

### Opción C: Heroku

1. Ve a [Heroku.com](https://heroku.com) y regístrate
2. Instala Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli
3. Crea una app:
   ```bash
   heroku create tu-nombre-app
   ```
4. Despliega:
   ```bash
   git push heroku main
   ```

---

## 🐳 Usar Docker Compose Localmente

Para ejecutar la aplicación con Docker en tu máquina:

```bash
# Construye y ejecuta
docker-compose up -d --build

# Verifica los logs
docker-compose logs -f

# Detiene la aplicación
docker-compose down
```

La aplicación estará disponible en: http://localhost:5000

---

## 🔐 Nota sobre Docker en Producción

Si despliegas en Render/Fly/Heroku, ten en cuenta:
- **No podrás acceder al Docker daemon del host** (es una limitación de seguridad)
- La aplicación funcionará en **modo demo** automáticamente
- Para análisis real, despliega en un VPS (DigitalOcean, AWS EC2, etc.) donde tengas control completo

---

## 📊 Ver los Resultados del Workflow

1. Ve a tu repositorio en GitHub
2. Haz clic en la pestaña **"Actions"**
3. Verás todos los workflows ejecutados
4. Haz clic en cualquiera para ver los detalles y logs

---

## 🎯 ¡Listo!

Tu proyecto ya está configurado para usar GitHub. Cada vez que hagas push:
- ✅ Se ejecutan las pruebas automáticamente
- ✅ Se escanea en busca de vulnerabilidades
- ✅ (Opcional) Se despliega automáticamente

¡Felicidades! 🎉
