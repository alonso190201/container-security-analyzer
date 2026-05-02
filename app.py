from flask import Flask, render_template, jsonify
import docker
from datetime import datetime, timedelta
from security_analyzer import SecurityAnalyzer
import random

app = Flask(__name__)
security_analyzer = SecurityAnalyzer()


def get_docker_client():
    try:
        return docker.from_env()
    except Exception:
        return None


def format_bytes(num):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if num < 1024.0:
            return f"{num:.2f} {unit}"
        num /= 1024.0
    return f"{num:.2f} PB"


DEMO_CONTAINERS = [
    {
        'id': 'abc123def456',
        'name': 'web-app-production',
        'image': 'nginx:alpine',
        'status': 'running',
        'created': (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S'),
        'is_demo': True,
        'security_score': 45,
        'risk_level': 'MEDIUM'
    },
    {
        'id': 'ghi789jkl012',
        'name': 'database-mysql',
        'image': 'mysql:8.0',
        'status': 'running',
        'created': (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d %H:%M:%S'),
        'is_demo': True,
        'security_score': 25,
        'risk_level': 'HIGH'
    },
    {
        'id': 'mno345pqr678',
        'name': 'redis-cache',
        'image': 'redis:7-alpine',
        'status': 'exited',
        'created': (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S'),
        'is_demo': True,
        'security_score': 75,
        'risk_level': 'LOW'
    },
    {
        'id': 'stu901vwx234',
        'name': 'api-gateway-secure',
        'image': 'traefik:v2.10',
        'status': 'running',
        'created': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
        'is_demo': True,
        'security_score': 85,
        'risk_level': 'SAFE'
    }
]


def generate_demo_security_report(container_data):
    score = container_data['security_score']
    risk_level = container_data['risk_level']
    
    checks = [
        {
            'name': 'Usuario no Root',
            'passed': score > 60,
            'severity': 'HIGH' if score <= 60 else 'NONE',
            'message': 'El contenedor se ejecuta como usuario no root' if score > 60 else 'El contenedor se ejecuta como usuario root - riesgo de seguridad',
            'recommendation': 'Usa un usuario no root en tu Dockerfile con la directiva USER',
            'explanation': 'Ejecutar contenedores como root es peligroso porque si el contenedor se ve comprometido, el atacante obtiene privilegios de root en el host. Siempre usa un usuario dedicado y sin privilegios.'
        },
        {
            'name': 'Modo Privilegiado',
            'passed': score > 30,
            'severity': 'CRITICAL' if score <= 30 else 'NONE',
            'message': 'Modo privilegiado desactivado' if score > 30 else 'Contenedor en modo privilegiado - riesgo crítico',
            'recommendation': 'Nunca uses el modo privilegiado en producción',
            'explanation': 'El modo privilegiado le da al contenedor acceso completo a todos los dispositivos del host y capacidades de root. Esto es equivalente a ejecutar procesos directamente en el host sin ninguna restricción.'
        },
        {
            'name': 'Detección de Secretos',
            'passed': score > 50,
            'severity': 'CRITICAL' if score <= 50 else 'NONE',
            'message': 'No se detectaron secretos en variables de entorno' if score > 50 else 'Se encontraron secretos potenciales: api_key, password',
            'recommendation': 'Usa Docker Secrets o un gestor de secretos en lugar de variables de entorno',
            'details': [{'type': 'api_key', 'env_var': 'API_KEY'}, {'type': 'password', 'env_var': 'DB_PASSWORD'}] if score <=50 else [],
            'explanation': 'Almacenar secretos (contraseñas, API keys, tokens) en variables de entorno es inseguro porque pueden ser vistas por cualquier proceso que pueda inspeccionar el contenedor o aparecer en logs.'
        },
        {
            'name': 'Exposición de Puertos',
            'passed': score > 40,
            'severity': 'HIGH' if score <= 40 else 'NONE',
            'message': 'No hay puertos de alto riesgo expuestos' if score > 40 else 'Puertos de alto riesgo expuestos: [3306 (MySQL), 22 (SSH)]',
            'recommendation': 'Evita exponer puertos sensibles directamente; usa redes internas',
            'details': [{'port': 3306, 'name': 'MySQL'}, {'port': 22, 'name': 'SSH'}] if score <=40 else [],
            'explanation': 'Puertos como SSH (22), bases de datos (3306, 5432, 27017) y Redis (6379) nunca deben estar expuestos directamente al internet. Usa redes Docker internas y accede a ellos solo a través de otros contenedores.'
        },
        {
            'name': 'Sistema de Archivos de Solo Lectura',
            'passed': score > 70,
            'severity': 'MEDIUM' if score <= 70 else 'NONE',
            'message': 'Sistema de archivos es de solo lectura' if score > 70 else 'Sistema de archivos es escribible - considera solo lectura',
            'recommendation': 'Usa la bandera --read-only y tmpfs para rutas que necesiten escritura',
            'explanation': 'Un sistema de archivos de solo lectura previene que un atacante modifique archivos dentro del contenedor o instale malware. Para rutas que necesiten escritura, usa volúmenes tmpfs.'
        },
        {
            'name': 'Capacidades de Linux',
            'passed': score > 55,
            'severity': 'HIGH' if score <= 55 else 'NONE',
            'message': 'Capacidades peligrosas están eliminadas' if score > 55 else 'El contenedor retiene capacidades de Linux peligrosas',
            'recommendation': 'Elimina todas las capacidades y añade solo las necesarias con --cap-drop all --cap-add ...',
            'explanation': 'Las capacidades de Linux otorgan privilegios específicos. CAP_SYS_ADMIN es casi equivalente a root, CAP_NET_ADMIN permite modificar la red, y CAP_SYS_PTRACE permite depurar cualquier proceso.'
        },
        {
            'name': 'Healthcheck',
            'passed': score > 65,
            'severity': 'LOW' if score <= 65 else 'NONE',
            'message': 'Healthcheck está configurado' if score > 65 else 'No hay healthcheck configurado',
            'recommendation': 'Añade una instrucción HEALTHCHECK a tu Dockerfile',
            'explanation': 'Los healthchecks permiten a Docker monitorear si tu aplicación está funcionando correctamente y reiniciar el contenedor si se bloquea o deja de responder.'
        },
        {
            'name': 'Política de Reinicio',
            'passed': score > 75,
            'severity': 'LOW' if score <= 75 else 'NONE',
            'message': 'Política de reinicio: unless-stopped' if score > 75 else 'Política de reinicio: no',
            'recommendation': 'Usa una política de reinicio apropiada para producción',
            'explanation': 'Las políticas de reinicio aseguran que tus contenedores se vuelvan a iniciar automáticamente si fallan o si el sistema se reinicia. "unless-stopped" es una buena opción para producción.'
        },
        {
            'name': 'Montajes de Volúmenes',
            'passed': score > 35,
            'severity': 'CRITICAL' if score <= 35 else 'NONE',
            'message': 'No hay rutas sensibles montadas' if score > 35 else 'Rutas sensibles montadas: ["/var/run/docker.sock"]',
            'recommendation': 'Evita montar rutas sensibles del host, especialmente el socket de Docker',
            'details': [{'path': '/var/run/docker.sock', 'description': 'Socket Docker (permite controlar Docker desde el contenedor)'}] if score <=35 else [],
            'explanation': 'Montar el socket Docker (/var/run/docker.sock) le da al contenedor control total sobre el daemon Docker, permitiendo crear, modificar y eliminar contenedores en el host. Esto es equivalente a acceso root.'
        },
        {
            'name': 'Modo de Red',
            'passed': score > 45,
            'severity': 'HIGH' if score <= 45 else 'NONE',
            'message': 'Usando modo de red aislado' if score > 45 else 'Usando modo de red host - expone la red del host',
            'recommendation': 'Usa redes bridge personalizadas en lugar del modo host',
            'explanation': 'El modo host elimina el aislamiento de red entre el contenedor y el host. El contenedor puede acceder a todos los servicios en la red del host y sus puertos se exponen directamente sin NAT.'
        }
    ]
    
    return {
        'overall_score': score,
        'risk_level': risk_level,
        'findings': checks,
        'checks': {check['name']: check for check in checks}
    }


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/containers')
def list_containers():
    client = get_docker_client()
    if not client:
        return jsonify(DEMO_CONTAINERS)
    
    try:
        containers = client.containers.list(all=True)
        container_list = []
        for container in containers:
            container_list.append({
                'id': container.short_id,
                'name': container.name,
                'image': container.image.tags[0] if container.image.tags else 'N/A',
                'status': container.status,
                'created': datetime.fromtimestamp(container.attrs['Created']).strftime('%Y-%m-%d %H:%M:%S'),
                'is_demo': False
            })
        return jsonify(container_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/containers/<container_id>/security')
def container_security(container_id):
    client = get_docker_client()
    
    demo_container = next((c for c in DEMO_CONTAINERS if c['id'] == container_id), None)
    if demo_container:
        return jsonify(generate_demo_security_report(demo_container))
    
    if not client:
        return jsonify({'error': 'Docker no está disponible'}), 503
    
    try:
        container = client.containers.get(container_id)
        security_report = security_analyzer.analyze_container_security(container)
        return jsonify(security_report)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
