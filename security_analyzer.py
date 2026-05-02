import re
from typing import Dict, List, Any


class SecurityAnalyzer:
    SECRET_PATTERNS = {
        'api_key': re.compile(r'(?i)(api[_-]?key|apikey|api[_-]?token)[\s:=]+([a-zA-Z0-9_\-]{16,})'),
        'password': re.compile(r'(?i)(password|passwd|pwd)[\s:=]+([a-zA-Z0-9_\-@#$%^&*+!]{8,})'),
        'private_key': re.compile(r'(?i)-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----'),
        'aws_secret': re.compile(r'(?i)aws[_-]?secret[_-]?access[_-]?key[\s:=]+([A-Za-z0-9/+=]{40})'),
        'aws_access': re.compile(r'(?i)aws[_-]?access[_-]?key[_-]?id[\s:=]+(AKIA[0-9A-Z]{16})'),
        'github_token': re.compile(r'(?i)gh[ps]_[A-Za-z0-9]{36,}'),
        'jwt_token': re.compile(r'eyJ[A-Za-z0-9_-]*\.eyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]*'),
        'database_url': re.compile(r'(?i)(mongodb|postgresql|mysql|redis)://([^:\s]+):([^@\s]+)@'),
    }

    HIGH_RISK_PORTS = {21, 22, 23, 3306, 5432, 27017, 6379, 1521, 1433}

    def __init__(self):
        pass

    def analyze_container_security(self, container) -> Dict[str, Any]:
        security_report = {
            'overall_score': 100,
            'risk_level': 'SAFE',
            'findings': [],
            'checks': {}
        }

        checks = [
            self.check_root_user,
            self.check_privileged_mode,
            self.check_secrets,
            self.check_ports,
            self.check_read_only_filesystem,
            self.check_capabilities,
            self.check_healthcheck,
            self.check_restart_policy,
            self.check_volume_mounts,
            self.check_network_mode
        ]

        for check in checks:
            result = check(container)
            security_report['checks'][result['name']] = result
            if result['severity'] in ['HIGH', 'CRITICAL']:
                security_report['overall_score'] -= 20
            elif result['severity'] == 'MEDIUM':
                security_report['overall_score'] -= 10
            elif result['severity'] == 'LOW':
                security_report['overall_score'] -= 5
            security_report['findings'].append(result)

        if security_report['overall_score'] >= 80:
            security_report['risk_level'] = 'SAFE'
        elif security_report['overall_score'] >= 60:
            security_report['risk_level'] = 'LOW'
        elif security_report['overall_score'] >= 40:
            security_report['risk_level'] = 'MEDIUM'
        else:
            security_report['risk_level'] = 'HIGH'

        security_report['overall_score'] = max(0, security_report['overall_score'])

        return security_report

    def check_root_user(self, container) -> Dict[str, Any]:
        user = container.attrs['Config'].get('User', '')
        passed = user not in ['', 'root', '0']
        return {
            'name': 'Usuario no Root',
            'passed': passed,
            'severity': 'HIGH' if not passed else 'NONE',
            'message': 'El contenedor se ejecuta como usuario no root' if passed else 'El contenedor se ejecuta como usuario root - riesgo de seguridad',
            'recommendation': 'Usa un usuario no root en tu Dockerfile con la directiva USER',
            'explanation': 'Ejecutar contenedores como root es peligroso porque si el contenedor se ve comprometido, el atacante obtiene privilegios de root en el host. Siempre usa un usuario dedicado y sin privilegios.'
        }

    def check_privileged_mode(self, container) -> Dict[str, Any]:
        privileged = container.attrs['HostConfig'].get('Privileged', False)
        return {
            'name': 'Modo Privilegiado',
            'passed': not privileged,
            'severity': 'CRITICAL' if privileged else 'NONE',
            'message': 'Modo privilegiado desactivado' if not privileged else 'Contenedor en modo privilegiado - riesgo crítico',
            'recommendation': 'Nunca uses el modo privilegiado en producción',
            'explanation': 'El modo privilegiado le da al contenedor acceso completo a todos los dispositivos del host y capacidades de root. Esto es equivalente a ejecutar procesos directamente en el host sin ninguna restricción.'
        }

    def check_secrets(self, container) -> Dict[str, Any]:
        env_vars = container.attrs['Config'].get('Env', [])
        found_secrets = []

        for env in env_vars:
            for secret_type, pattern in self.SECRET_PATTERNS.items():
                if pattern.search(env):
                    found_secrets.append({
                        'type': secret_type,
                        'env_var': env.split('=')[0]
                    })

        return {
            'name': 'Detección de Secretos',
            'passed': len(found_secrets) == 0,
            'severity': 'CRITICAL' if len(found_secrets) > 0 else 'NONE',
            'message': 'No se detectaron secretos en variables de entorno' if len(found_secrets) == 0 else f'Se encontraron secretos potenciales: {[s["type"] for s in found_secrets]}',
            'recommendation': 'Usa Docker Secrets o un gestor de secretos en lugar de variables de entorno',
            'details': found_secrets,
            'explanation': 'Almacenar secretos (contraseñas, API keys, tokens) en variables de entorno es inseguro porque pueden ser vistas por cualquier proceso que pueda inspeccionar el contenedor o aparecer en logs.'
        }

    def check_ports(self, container) -> Dict[str, Any]:
        ports = container.attrs['NetworkSettings'].get('Ports', {})
        exposed_high_risk = []
        port_names = {21: 'FTP', 22: 'SSH', 23: 'Telnet', 3306: 'MySQL', 5432: 'PostgreSQL', 27017: 'MongoDB', 6379: 'Redis', 1521: 'Oracle', 1433: 'SQL Server'}

        if ports:
            for port_mapping in ports.keys():
                if port_mapping:
                    port_num = int(port_mapping.split('/')[0])
                    if port_num in self.HIGH_RISK_PORTS:
                        exposed_high_risk.append({
                            'port': port_num,
                            'name': port_names.get(port_num, 'Unknown')
                        })

        return {
            'name': 'Exposición de Puertos',
            'passed': len(exposed_high_risk) == 0,
            'severity': 'HIGH' if len(exposed_high_risk) > 0 else 'NONE',
            'message': 'No hay puertos de alto riesgo expuestos' if len(exposed_high_risk) == 0 else f'Puertos de alto riesgo expuestos: {[f"{p["port"]} ({p["name"]})" for p in exposed_high_risk]}',
            'recommendation': 'Evita exponer puertos sensibles directamente; usa redes internas',
            'details': exposed_high_risk,
            'explanation': 'Puertos como SSH (22), bases de datos (3306, 5432, 27017) y Redis (6379) nunca deben estar expuestos directamente al internet. Usa redes Docker internas y accede a ellos solo a través de otros contenedores.'
        }

    def check_read_only_filesystem(self, container) -> Dict[str, Any]:
        read_only = container.attrs['HostConfig'].get('ReadonlyRootfs', False)
        return {
            'name': 'Sistema de Archivos de Solo Lectura',
            'passed': read_only,
            'severity': 'MEDIUM' if not read_only else 'NONE',
            'message': 'Sistema de archivos es de solo lectura' if read_only else 'Sistema de archivos es escribible - considera solo lectura',
            'recommendation': 'Usa la bandera --read-only y tmpfs para rutas que necesiten escritura',
            'explanation': 'Un sistema de archivos de solo lectura previene que un atacante modifique archivos dentro del contenedor o instale malware. Para rutas que necesiten escritura, usa volúmenes tmpfs.'
        }

    def check_capabilities(self, container) -> Dict[str, Any]:
        cap_drop = container.attrs['HostConfig'].get('CapDrop', [])
        dangerous_capabilities = ['CAP_SYS_ADMIN', 'CAP_NET_ADMIN', 'CAP_SYS_PTRACE']
        has_dangerous = any(cap not in cap_drop for cap in dangerous_capabilities)

        return {
            'name': 'Capacidades de Linux',
            'passed': not has_dangerous,
            'severity': 'HIGH' if has_dangerous else 'NONE',
            'message': 'Capacidades peligrosas están eliminadas' if not has_dangerous else 'El contenedor retiene capacidades de Linux peligrosas',
            'recommendation': 'Elimina todas las capacidades y añade solo las necesarias con --cap-drop all --cap-add ...',
            'explanation': 'Las capacidades de Linux otorgan privilegios específicos. CAP_SYS_ADMIN es casi equivalente a root, CAP_NET_ADMIN permite modificar la red, y CAP_SYS_PTRACE permite depurar cualquier proceso.'
        }

    def check_healthcheck(self, container) -> Dict[str, Any]:
        healthcheck = container.attrs['Config'].get('Healthcheck', {})
        has_healthcheck = healthcheck and healthcheck.get('Test') != ['NONE']
        return {
            'name': 'Healthcheck',
            'passed': has_healthcheck,
            'severity': 'LOW' if not has_healthcheck else 'NONE',
            'message': 'Healthcheck está configurado' if has_healthcheck else 'No hay healthcheck configurado',
            'recommendation': 'Añade una instrucción HEALTHCHECK a tu Dockerfile',
            'explanation': 'Los healthchecks permiten a Docker monitorear si tu aplicación está funcionando correctamente y reiniciar el contenedor si se bloquea o deja de responder.'
        }

    def check_restart_policy(self, container) -> Dict[str, Any]:
        restart_policy = container.attrs['HostConfig'].get('RestartPolicy', {}).get('Name', '')
        return {
            'name': 'Política de Reinicio',
            'passed': restart_policy in ['on-failure', 'unless-stopped'],
            'severity': 'LOW' if not restart_policy else 'NONE',
            'message': f'Política de reinicio: {restart_policy}',
            'recommendation': 'Usa una política de reinicio apropiada para producción',
            'explanation': 'Las políticas de reinicio aseguran que tus contenedores se vuelvan a iniciar automáticamente si fallan o si el sistema se reinicia. "unless-stopped" es una buena opción para producción.'
        }

    def check_volume_mounts(self, container) -> Dict[str, Any]:
        mounts = container.attrs.get('Mounts', [])
        sensitive_mounts = []
        mount_descriptions = {
            '/var/run/docker.sock': 'Socket Docker (permite controlar Docker desde el contenedor)',
            '/etc': 'Directorio de configuración del sistema',
            '/root': 'Directorio home del usuario root',
            '/home': 'Directorios home de usuarios'
        }

        for mount in mounts:
            source = mount.get('Source', '')
            for sensitive_path, description in mount_descriptions.items():
                if sensitive_path in source:
                    sensitive_mounts.append({
                        'path': source,
                        'description': description
                    })

        return {
            'name': 'Montajes de Volúmenes',
            'passed': len(sensitive_mounts) == 0,
            'severity': 'CRITICAL' if len(sensitive_mounts) > 0 else 'NONE',
            'message': 'No hay rutas sensibles montadas' if len(sensitive_mounts) == 0 else f'Rutas sensibles montadas: {[m["path"] for m in sensitive_mounts]}',
            'recommendation': 'Evita montar rutas sensibles del host, especialmente el socket de Docker',
            'details': sensitive_mounts,
            'explanation': 'Montar el socket Docker (/var/run/docker.sock) le da al contenedor control total sobre el daemon Docker, permitiendo crear, modificar y eliminar contenedores en el host. Esto es equivalente a acceso root.'
        }

    def check_network_mode(self, container) -> Dict[str, Any]:
        network_mode = container.attrs['HostConfig'].get('NetworkMode', '')
        is_host_network = network_mode == 'host'
        return {
            'name': 'Modo de Red',
            'passed': not is_host_network,
            'severity': 'HIGH' if is_host_network else 'NONE',
            'message': 'Usando modo de red aislado' if not is_host_network else 'Usando modo de red host - expone la red del host',
            'recommendation': 'Usa redes bridge personalizadas en lugar del modo host',
            'explanation': 'El modo host elimina el aislamiento de red entre el contenedor y el host. El contenedor puede acceder a todos los servicios en la red del host y sus puertos se exponen directamente sin NAT.'
        }
