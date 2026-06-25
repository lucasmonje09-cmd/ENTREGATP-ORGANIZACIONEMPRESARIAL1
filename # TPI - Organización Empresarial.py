"""
TECNICATURA UNIVERSITARIA EN PROGRAMACIÓN A DISTANCIA
Trabajo Práctico Integrador - Organización Empresarial

SIMULADOR DE CHATBOT ADMINISTRATIVO: GESTIÓN DE VACACIONES
Alumno: Lucas Eduardo Monje
Profesor: Gabriela Martínez

Descripción: Este script implementa un chatbot que automatiza el proceso
de solicitud y gestión de vacaciones mediante una Máquina de Estados.
La lógica responde al modelo BPMN diseñado para este proceso.
"""

from datetime import datetime
import json

# ============================================================================
# BASE DE DATOS SIMULADA (Persistencia de Datos)
# ============================================================================

base_datos_empleados = {
    "11111111": {
        "nombre": "Ada Lovelace",
        "departamento": "Tecnología",
        "dias_vacaciones": 14,
        "dias_tomados_anio": 0,
        "solicitudes": []
    },
    "22222222": {
        "nombre": "Alan Turing",
        "departamento": "Desarrollo",
        "dias_vacaciones": 5,
        "dias_tomados_anio": 9,
        "solicitudes": []
    },
    "33333333": {
        "nombre": "Grace Hopper",
        "departamento": "Infraestructura",
        "dias_vacaciones": 21,
        "dias_tomados_anio": 3,
        "solicitudes": []
    },
    "44444444": {
        "nombre": "Steve Jobs",
        "departamento": "Innovación",
        "dias_vacaciones": 0,
        "dias_tomados_anio": 15,
        "solicitudes": []
    },
    "55555555": {
        "nombre": "Linus Torvalds",
        "departamento": "Sistemas",
        "dias_vacaciones": 18,
        "dias_tomados_anio": 2,
        "solicitudes": []
    }
}

# Diccionario para mapear estados a nombres legibles (Máquina de Estados)
ESTADOS = {
    0: "INICIO",
    1: "ESPERANDO_DNI",
    2: "ESPERANDO_DIAS",
    3: "CONFIRMACION",
    4: "PROCESANDO",
    5: "FINALIZADO"
}

# ============================================================================
# CLASE MÁQUINA DE ESTADOS - Gestiona el flujo de la conversación
# ============================================================================

class MaquinaEstados:
    """
    Implementa una Máquina de Estados para controlar el flujo del chatbot.
    Cada estado representa una etapa diferente del proceso de solicitud.
    
    Estados:
    0 - INICIO: Bienvenida inicial
    1 - ESPERANDO_DNI: Esperando que el usuario ingrese su DNI
    2 - ESPERANDO_DIAS: Esperando que el usuario indique días a solicitar
    3 - CONFIRMACION: Confirmación de la solicitud
    4 - PROCESANDO: Procesando cambios en BD
    5 - FINALIZADO: Proceso completado, opción de nueva solicitud
    """
    
    def __init__(self):
        self.estado_actual = 0
        self.dni_actual = ""
        self.dias_solicitados = 0
        self.historial_estados = []
    
    def transicionar(self, nuevo_estado):
        """Registra la transición de estados para auditoría"""
        self.historial_estados.append({
            "desde": ESTADOS[self.estado_actual],
            "hacia": ESTADOS[nuevo_estado],
            "timestamp": datetime.now().isoformat()
        })
        self.estado_actual = nuevo_estado
    
    def obtener_estado_actual(self):
        """Retorna el nombre legible del estado actual"""
        return ESTADOS[self.estado_actual]


# ============================================================================
# FUNCIONES DE VALIDACIÓN (Robustez - Unhappy Path)
# ============================================================================

def validar_dni(dni):
    """
    Valida el formato del DNI.
    Retorna: (es_valido: bool, mensaje_error: str)
    
    Reglas:
    - Solo contiene dígitos
    - Tiene entre 7 y 8 caracteres (formato argentino)
    - No está vacío
    """
    if not dni:
        return False, "El DNI no puede estar vacío."
    
    if not dni.isdigit():
        return False, "El DNI solo debe contener números (sin puntos ni espacios)."
    
    if len(dni) < 7 or len(dni) > 8:
        return False, "El DNI debe tener entre 7 y 8 dígitos."
    
    return True, ""


def validar_cantidad_dias(dias_str, dias_disponibles):
    """
    Valida la cantidad de días solicitados.
    Retorna: (es_valido: bool, dias: int, mensaje_error: str)
    
    Reglas:
    - Debe ser un número entero
    - Debe ser >= 1
    - No puede exceder el saldo disponible
    - No puede ser un número negativo
    """
    if not dias_str:
        return False, 0, "Debes ingresar una cantidad de días."
    
    if not dias_str.isdigit():
        return False, 0, "La cantidad de días debe ser un número entero positivo."
    
    dias = int(dias_str)
    
    if dias <= 0:
        return False, 0, "Debes solicitar al menos 1 día."
    
    if dias > dias_disponibles:
        return False, 0, f"No podés solicitar {dias} días. Tu saldo es de {dias_disponibles} días."
    
    return True, dias, ""


def dni_existe_en_bd(dni):
    """Verifica si el DNI existe en la base de datos (Gateway)"""
    return dni in base_datos_empleados


def tiene_saldo_disponible(dni):
    """Verifica si el empleado tiene días disponibles (Gateway)"""
    return base_datos_empleados[dni]['dias_vacaciones'] > 0


# ============================================================================
# FUNCIONES DE LÓGICA DE NEGOCIO
# ============================================================================

def registrar_solicitud(dni, dias, estado):
    """
    Registra la solicitud en el historial del empleado.
    Esta información es vital para auditoría y reportes.
    """
    solicitud = {
        "fecha": datetime.now().isoformat(),
        "dias_solicitados": dias,
        "estado": estado,
        "saldo_anterior": base_datos_empleados[dni]['dias_vacaciones'],
        "saldo_posterior": base_datos_empleados[dni]['dias_vacaciones'] - dias if estado == "APROBADA" else base_datos_empleados[dni]['dias_vacaciones']
    }
    base_datos_empleados[dni]['solicitudes'].append(solicitud)


def procesar_solicitud(dni, dias):
    """
    Procesa la solicitud y actualiza la base de datos.
    Retorna: (éxito: bool, mensaje: str)
    """
    try:
        empleado = base_datos_empleados[dni]
        
        # Validación final antes de procesar
        if dias > empleado['dias_vacaciones']:
            registrar_solicitud(dni, dias, "RECHAZADA")
            return False, f"Saldo insuficiente. Disponibles: {empleado['dias_vacaciones']} días."
        
        # Actualizar saldo
        base_datos_empleados[dni]['dias_vacaciones'] -= dias
        base_datos_empleados[dni]['dias_tomados_anio'] += dias
        
        # Registrar en historial
        registrar_solicitud(dni, dias, "APROBADA")
        
        return True, f"Solicitud de {dias} días aprobada exitosamente."
    
    except Exception as e:
        return False, f"Error al procesar la solicitud: {str(e)}"


# ============================================================================
# FUNCIÓN PRINCIPAL DEL CHATBOT
# ============================================================================

def chatbot_vacaciones():
    """
    Función principal que implementa el flujo del chatbot.
    Utiliza la Máquina de Estados para controlar el proceso.
    """
    
    maquina = MaquinaEstados()
    contador_intentos = 0
    max_intentos = 3
    
    print("\n" + "="*70)
    print(" " * 15 + "🤖 ASISTENTE DE GESTIÓN DE VACACIONES 🤖")
    print("="*70)
    print("(Escriba 'salir' en cualquier momento para terminar)")
    print("(Escriba 'ayuda' para obtener instrucciones)")
    print("="*70 + "\n")
    
    while True:
        # ESTADO 0: INICIO - Bienvenida
        if maquina.estado_actual == 0:
            print("\n📋 Bot: ¡Hola! Soy el asistente de RRHH.")
            print("      Puedo ayudarte a consultar y solicitar días de vacaciones.")
            print("      Por favor, ingresá tu DNI para comenzar (solo números):\n")
            maquina.transicionar(1)
            contador_intentos = 0
        
        # ESTADO 1: ESPERANDO_DNI - Validar entrada del usuario
        elif maquina.estado_actual == 1:
            entrada_usuario = input("👤 Usuario: ").strip()
            
            # Validaciones de entrada
            if entrada_usuario.lower() == 'salir':
                print("🚪 Bot: Gracias por usar nuestro asistente. ¡Hasta luego!")
                break
            
            if entrada_usuario.lower() == 'ayuda':
                print("❓ Bot: Pasos para solicitar vacaciones:")
                print("   1. Ingresa tu DNI (sin puntos ni espacios)")
                print("   2. Verifica tu saldo de días disponibles")
                print("   3. Ingresa la cantidad de días que deseas solicitar")
                print("   4. Confirma la operación")
                continue
            
            # Gateway 1: Validar formato de DNI
            es_valido, mensaje_error = validar_dni(entrada_usuario)
            
            if not es_valido:
                contador_intentos += 1
                print(f"❌ Bot: {mensaje_error}")
                if contador_intentos >= max_intentos:
                    print(f"⚠️  Bot: Llegaste al máximo de intentos ({max_intentos}).")
                    print("   Operación cancelada. Escribe 'salir' para terminar o intenta nuevamente.\n")
                    maquina.transicionar(0)
                continue
            
            # Gateway 2: Verificar si DNI existe en BD
            if not dni_existe_en_bd(entrada_usuario):
                contador_intentos += 1
                print(f"❌ Bot: No encontré el DNI {entrada_usuario} en nuestra base de datos.")
                if contador_intentos >= max_intentos:
                    print(f"⚠️  Bot: Llegaste al máximo de intentos ({max_intentos}).")
                    print("   Operación cancelada. Escribe 'salir' para terminar o intenta nuevamente.\n")
                    maquina.transicionar(0)
                continue
            
            # DNI válido y existe en BD - Transicionar a siguiente estado
            maquina.dni_actual = entrada_usuario
            empleado = base_datos_empleados[maquina.dni_actual]
            
            print(f"\n✅ Bot: ¡Hola {empleado['nombre']}!")
            print(f"   Departamento: {empleado['departamento']}")
            print(f"   Días disponibles: {empleado['dias_vacaciones']}")
            print(f"   Días tomados este año: {empleado['dias_tomados_anio']}\n")
            
            # Gateway 3: ¿Tiene días disponibles?
            if tiene_saldo_disponible(maquina.dni_actual):
                print("📅 Bot: ¿Cuántos días te gustaría solicitar?\n")
                maquina.transicionar(2)
                contador_intentos = 0
            else:
                print("⚠️  Bot: Lamentablemente no tenés días disponibles por el momento.")
                print("   Contacta a RRHH para más información.\n")
                maquina.transicionar(0)
        
        # ESTADO 2: ESPERANDO_DIAS - Validar cantidad de días
        elif maquina.estado_actual == 2:
            entrada_usuario = input("🗓️  Usuario: ").strip()
            
            if entrada_usuario.lower() == 'salir':
                print("🚪 Bot: Operación cancelada. ¡Hasta luego!")
                break
            
            empleado = base_datos_empleados[maquina.dni_actual]
            es_valido, dias, mensaje_error = validar_cantidad_dias(
                entrada_usuario,
                empleado['dias_vacaciones']
            )
            
            if not es_valido:
                contador_intentos += 1
                print(f"❌ Bot: {mensaje_error}")
                if contador_intentos >= max_intentos:
                    print(f"⚠️  Bot: Llegaste al máximo de intentos ({max_intentos}).")
                    print("   Operación cancelada.\n")
                    maquina.transicionar(0)
                continue
            
            # Días válidos
            maquina.dias_solicitados = dias
            print(f"\n📝 Bot: Resumen de tu solicitud:")
            print(f"   Empleado: {empleado['nombre']}")
            print(f"   Días solicitados: {dias}")
            print(f"   Saldo actual: {empleado['dias_vacaciones']} días")
            print(f"   Saldo después de aprobación: {empleado['dias_vacaciones'] - dias} días\n")
            print("   ¿Confirmás esta solicitud? (sí/no)\n")
            maquina.transicionar(3)
            contador_intentos = 0
        
        # ESTADO 3: CONFIRMACION - Verificar si el usuario confirma
        elif maquina.estado_actual == 3:
            entrada_usuario = input("✔️  Usuario: ").strip().lower()
            
            if entrada_usuario == 'salir':
                print("🚪 Bot: Operación cancelada. ¡Hasta luego!")
                break
            
            if entrada_usuario in ['si', 'sí', 'yes', 'y']:
                maquina.transicionar(4)
            elif entrada_usuario in ['no', 'n']:
                print("🔄 Bot: Entendido. Volvamos al inicio.\n")
                maquina.transicionar(0)
            else:
                print("❌ Bot: Por favor, respondé 'sí' o 'no'.\n")
        
        # ESTADO 4: PROCESANDO - Procesar en BD
        elif maquina.estado_actual == 4:
            exito, mensaje = procesar_solicitud(maquina.dni_actual, maquina.dias_solicitados)
            
            if exito:
                print(f"\n🎉 Bot: ¡ÉXITO!")
                print(f"   {mensaje}")
                empleado = base_datos_empleados[maquina.dni_actual]
                print(f"   Tu nuevo saldo: {empleado['dias_vacaciones']} días")
                print(f"   ¡Que disfrutes tu descanso! 🏖️\n")
                maquina.transicionar(5)
            else:
                print(f"\n❌ Bot: Error - {mensaje}")
                print("   Por favor, intenta nuevamente.\n")
                maquina.transicionar(0)
        
        # ESTADO 5: FINALIZADO - Opción de nueva solicitud
        elif maquina.estado_actual == 5:
            print("Bot: ¿Deseas hacer otra solicitud o consulta? (sí/no)\n")
            entrada_usuario = input("👤 Usuario: ").strip().lower()
            
            if entrada_usuario in ['si', 'sí', 'yes', 'y']:
                maquina.transicionar(0)
            else:
                print("\n🚪 Bot: Gracias por usar nuestro asistente. ¡Hasta luego!")
                print("   Historial de transacciones guardado.")
                break


# ============================================================================
# FUNCIÓN DE REPORTE (Funcionalidad Adicional)
# ============================================================================

def generar_reporte_solicitudes(dni=None):
    """
    Genera un reporte de solicitudes de un empleado o de todos.
    Útil para auditoría y análisis.
    """
    print("\n" + "="*70)
    print("REPORTE DE SOLICITUDES DE VACACIONES")
    print("="*70 + "\n")
    
    if dni and dni in base_datos_empleados:
        empleados = {dni: base_datos_empleados[dni]}
    else:
        empleados = base_datos_empleados
    
    for dni_emp, datos in empleados.items():
        print(f"👤 {datos['nombre']} (DNI: {dni_emp})")
        print(f"   Departamento: {datos['departamento']}")
        print(f"   Días disponibles: {datos['dias_vacaciones']}")
        print(f"   Días tomados este año: {datos['dias_tomados_anio']}")
        
        if datos['solicitudes']:
            print(f"   Historial de solicitudes:")
            for i, sol in enumerate(datos['solicitudes'], 1):
                print(f"      {i}. {sol['fecha']} - {sol['dias_solicitados']} días - {sol['estado']}")
        else:
            print(f"   Sin solicitudes registradas")
        print()


# ============================================================================
# PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    # Ejecutar el chatbot
    chatbot_vacaciones()
    
    # Opcional: Mostrar reporte final
    print("\n" + "="*70)
    respuesta = input("¿Deseas ver el reporte de solicitudes? (sí/no): ").strip().lower()
    if respuesta in ['si', 'sí', 'yes', 'y']:
        generar_reporte_solicitudes()
    
    print("\n🔚 Simulación finalizada.")