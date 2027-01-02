print("Funciones en Python - Venta de Cursos")

def saludar_estudiante():
    print("Hola, bienvenido a la tienda de cursos")

saludar_estudiante()

def inscribir_estudiante(estudiante):
    print(estudiante, "se inscribio en el curso")

inscribir_estudiante("Victor")
inscribir_estudiante("Carlos")
inscribir_estudiante("Maria")
inscribir_estudiante("Ana")

def calcular_total(precio, cantidad):
    total = precio * cantidad
    return total

resultado = calcular_total(15, 2)
print("El total de Victor Pinargote es:", resultado)

resultado = calcular_total(20, 3)
print("El total del estudiante es:", resultado)

def revisar_descuento(nombre, cantidad_cursos):
    if cantidad_cursos >= 3:
        print(f"{nombre} tiene descuento especial en sus cursos")
    else:
        print(f"{nombre} paga el precio normal del curso")

revisar_descuento("Victor", 4)
revisar_descuento("Carlos", 1)

nombre_curso: str = "Python Basico"
modulos: int = 8
precio: float = 19.99
disponible: bool = True

def calcular_precio_final(precio_base: float, cantidad: int) -> float:
    return precio_base * cantidad

total_final: float = calcular_precio_final(25.0, 2)
print("Total final calculado:", total_final)