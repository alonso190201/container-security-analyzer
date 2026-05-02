import docker
import json
from datetime import datetime


class ContainerAnalyzer:
    def __init__(self):
        self.client = docker.from_env()

    def list_containers(self, all_containers=False):
        containers = self.client.containers.list(all=all_containers)
        container_list = []
        for container in containers:
            container_info = {
                "id": container.short_id,
                "name": container.name,
                "image": container.image.tags[0] if container.image.tags else "N/A",
                "status": container.status,
                "created": datetime.fromtimestamp(container.attrs["Created"]).strftime("%Y-%m-%d %H:%M:%S"),
                "ports": container.attrs["NetworkSettings"]["Ports"]
            }
            container_list.append(container_info)
        return container_list

    def get_container_details(self, container_id):
        container = self.client.containers.get(container_id)
        details = {
            "id": container.id,
            "name": container.name,
            "image": container.image.tags[0] if container.image.tags else "N/A",
            "status": container.status,
            "created": datetime.fromtimestamp(container.attrs["Created"]).strftime("%Y-%m-%d %H:%M:%S"),
            "command": container.attrs["Config"]["Cmd"],
            "ports": container.attrs["NetworkSettings"]["Ports"],
            "volumes": container.attrs["Mounts"],
            "environment": container.attrs["Config"]["Env"],
            "restart_policy": container.attrs["HostConfig"]["RestartPolicy"]
        }
        return details

    def get_container_stats(self, container_id):
        container = self.client.containers.get(container_id)
        stats = container.stats(stream=False)
        return stats


def main():
    analyzer = ContainerAnalyzer()
    print("=" * 60)
    print("ANALIZADOR DE CONTENEDORES DOCKER")
    print("=" * 60)
    
    print("\n1. Listar contenedores en ejecución")
    print("2. Listar todos los contenedores")
    print("3. Ver detalles de un contenedor")
    print("4. Ver estadísticas de un contenedor")
    print("5. Salir")
    
    while True:
        choice = input("\nSeleccione una opción: ")
        
        if choice == "1":
            containers = analyzer.list_containers(all_containers=False)
            print("\nContenedores en ejecución:")
            print("-" * 60)
            for cnt in containers:
                print(f"ID: {cnt['id']}")
                print(f"Nombre: {cnt['name']}")
                print(f"Imagen: {cnt['image']}")
                print(f"Estado: {cnt['status']}")
                print("-" * 60)
        
        elif choice == "2":
            containers = analyzer.list_containers(all_containers=True)
            print("\nTodos los contenedores:")
            print("-" * 60)
            for cnt in containers:
                print(f"ID: {cnt['id']}")
                print(f"Nombre: {cnt['name']}")
                print(f"Imagen: {cnt['image']}")
                print(f"Estado: {cnt['status']}")
                print("-" * 60)
        
        elif choice == "3":
            container_id = input("Ingrese el ID del contenedor: ")
            try:
                details = analyzer.get_container_details(container_id)
                print("\nDetalles del contenedor:")
                print(json.dumps(details, indent=2, ensure_ascii=False))
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == "4":
            container_id = input("Ingrese el ID del contenedor: ")
            try:
                stats = analyzer.get_container_stats(container_id)
                print("\nEstadísticas del contenedor:")
                print(f"CPU Usage: {stats['cpu_stats']['cpu_usage']['total_usage']}")
                print(f"Memory Usage: {stats['memory_stats']['usage']} bytes")
                print(f"Memory Limit: {stats['memory_stats']['limit']} bytes")
            except Exception as e:
                print(f"Error: {e}")
        
        elif choice == "5":
            print("¡Hasta pronto!")
            break
        
        else:
            print("Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    main()
