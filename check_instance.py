# check_instance.py
from qiskit_ibm_runtime import QiskitRuntimeService

print("Conectando a IBM Quantum para listar tus instancias...")

try:
    # Nos conectamos sin especificar una instancia para poder listarlas.
    service = QiskitRuntimeService()
    
    # Pedimos la lista de instancias a las que tienes acceso.
    instances = service.instances()
    
    print("\n✅ Conexión exitosa. Estas son tus instancias disponibles:")
    
    # --- CORRECCIÓN AQUÍ ---
    # La lista 'instances' contiene diccionarios, no objetos.
    # Se accede al nombre usando ['name'].
    for inst in instances:
        print(f"- {inst['name']}")

    if not instances:
        print("\nNo se encontraron instancias.")

except Exception as e:
    print(f"\n❌ Ocurrió un error: {e}")