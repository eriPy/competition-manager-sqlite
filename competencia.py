import sqlite3
from datetime import datetime
conexion = sqlite3.connect("../programacio/data/competencia.db")#conectamos sql con un archivo, le damos la ruta donde debe de estar de paso
cursor = conexion.cursor()#el cursor es quien ejecuta ordenes en sql

#de esta forma se crea una tabla, se crean las tablas primero
cursor.execute("""
CREATE TABLE IF NOT EXISTS administrador (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS participantes (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    puntuacion INTEGER DEFAULT 0)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS historial_competencias (
    id INTEGER PRIMARY KEY,
    ganadores TEXT,
    puntuaciones TEXT,
    fecha INTEGER)
""")
#se crea una tabla para almacenar los nombres de los votantes y asi se evitan votos repetidos
cursor.execute("""
CREATE TABLE IF NOT EXISTS votantes (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL)
""")

#ingresamos el nombre del administrador, pero antes verificamos si no existe el admin
existe_admin = cursor.execute("SELECT * FROM administrador WHERE nombre = ?", ('admin', )).fetchone()
if existe_admin is None:#si no existe lo añadimos, y si existe no haremos nada
    cursor.execute("INSERT INTO administrador (nombre) VALUES ('admin')")
conexion.commit()#actualizamos para guardar los datos

#ahora pedimos datos para crear el interfaz de ingreso
#funcion para buscar en la tabla de participantes
def buscar_nombre(nombre):
    resultado = cursor.execute(
        "SELECT * FROM participantes WHERE nombre = ?", (nombre, )
    ).fetchall()
    return resultado
#funcion para buscar nombres de votantes
def buscar_nombre_votante(nombre):
    resultado = cursor.execute(
        "SELECT * FROM votantes WHERE nombre = ?", (nombre, )
    ).fetchall()
    return resultado#se devuelve el resultado

#funcion para agregar participantes a la tabla, a id no se le ingresa valor, porque sql ya le dara un valor en cadena, si no hay 1, le dara ese
def funcion_agregar_participante(nombre, descripcion):
    #primero comprobamos si el participante no esta ya en la tabla
    if not buscar_nombre(nombre):#si no existe lo ingresamos a la tabla
        cursor.execute(
            "INSERT INTO participantes (nombre, descripcion, puntuacion) VALUES (?, ?, 0)", (nombre, descripcion))
        conexion.commit()
    else:#si no damos un mensaje
        print("Este participante ya esta inscripto")

#funcion para eliminar participantes
def funcion_eliminar(nombre):
    if not buscar_nombre(nombre):
        print("Este participante no existe")
    else:
        cursor.execute(
            "DELETE FROM participantes WHERE nombre = ?", (nombre, )
        )
        conexion.commit()

def menu_de_opciones(opciones, votante):
    match opciones:
        case 1:
            nombre = input("Para ingresar necesita un nombre: ")
            descripcion = input("para ingresar necesita una descripcion ")
            if not nombre or not descripcion:#si algnuno de esta vacia dara este mensaje
                print("debes ingresar un dato")
                return
            funcion_agregar_participante(nombre, descripcion)#si todo esta bien agregamos los datos
            print("Participante agregado con exito")
        case 2:
            voto = input("A que participante le daras un voto? ")
            if not voto:
                print("Debes ingresar un nombre")
                return
            actualizar_datos(voto, votante)
            print(f"haz apoyado a {voto}")

#funcion para actualizar los datos de la tabla cuando se vote por un competidor     
def actualizar_datos(nombre, votante):
    if not buscar_nombre(nombre):
        print("ese participante no existe")
    elif buscar_nombre_votante(votante):
        print("Usted ya dio un voto")
    else:
        cursor.execute(
            "UPDATE participantes SET puntuacion = puntuacion + 1 WHERE nombre = ?", (nombre, )#sumamos 1 a la puntuacion del participante
        )
        cursor.execute(
            "INSERT INTO votantes (nombre) VALUES (?)", (votante,)
        )
        conexion.commit()#se actualizan los datos
        
#funcion para enviar datos a la nueva tabla de competencia
def enviar_datos():
    fecha = datetime.now().date()
    datos = cursor.execute(#seleccionamos solo las columnas de nombre y puntuacion
        "SELECT nombre, puntuacion FROM participantes ORDER BY puntuacion DESC LIMIT 3"
    ).fetchall()#colocamos los datos de la tabla anterior mas la feca actual
    ganadores = ", ".join(nombre for nombre, _ in datos)
    puntuaciones = ", ".join(
        str(puntuacion) for _, puntuacion in datos
    )
    cursor.execute(
        "INSERT INTO historial_competencias (ganadores, puntuaciones, fecha) VALUES (?, ?, ?)", (ganadores, puntuaciones, fecha)
    )
    print("Datos guardados con existo")
    cursor.execute(#eliminamos todos los datos de participantes y votantes para volver a empezar
        "DELETE FROM participantes"
    )
    cursor.execute(
        "DELETE FROM votantes"
    )
    conexion.commit()#actualizamos

menu = True#true para activar el menu
contador = 0#contador para que en el while muestre un saludo distinto
#primero preguntamos quien es para confirmar si es usuario o participante
while menu:
    print("PARTICIPANTES")
    #agaramos todos los datos de la tabla y lo hacemos lista en orden descenter de la puntuacion
    participantes = cursor.execute("SELECT * FROM participantes ORDER BY puntuacion DESC").fetchall()
    for p in participantes:
        nombre_p = p[1]#sacamos los datos que queremos mostrar en orden
        descripcion_p = p[2]
        puntuacion_p = p[3]#hacemos el diseño de la tabla de participantes a mostrar
        print(f"nombre: {nombre_p} | descipcion: {descripcion_p} | puntacion: {puntuacion_p}")
        print("___________________________________________________")
        print("")

    #se busca si es el administrador
    usuario = input("Buenos dias,Ingrese su nombre ")
    #buscamos si coincide
    coincide = cursor.execute("SELECT * FROM administrador WHERE nombre = ?", (usuario, )).fetchone()

    #si no es el admin
    if coincide is None:
        if contador == 0:#si el conntador es igual a 0, osea el primer intento
            print("1. Ingresar\n2. Votar\n3. Salir\n")
            opciones = int(input("Bienvenido a la competencia, ¿que desea hacer el dia de hoy? "))
            menu_de_opciones(opciones, usuario)
            if opciones == 3:
                break
            if opciones == 4:
                continue
        else:#si ya ha hecho mas de un intento
            print("1. Ingresar\n2. Votar\n3. Salir")
            opciones = int(input("¿Desea seguir en el menu? "))
            menu_de_opciones(opciones, usuario)
            if opciones == 3:
                break

    else:#si encontro algo es un admin
        print("Bienvenido amdinistrador")
        opciones = int(input(
            "1. Eliminar participante\n2. Terminar la competencia\n3. ver competencias anteriores\n4. Salir\n¿Que desea hacer en esta sesion? "))
        if opciones == 1:
            nombre_participante = input("Ingrese el nombe del participante que desee eliminar: ")
            if not nombre_participante:
                print("Debe ingresar el nombre de un participante")
            else:
                funcion_eliminar(nombre_participante)
                print("Participante eliminado")
        elif opciones == 2:
            enviar_datos()
            print("La competencia a terminado")
        elif opciones == 3:
            tabla = cursor.execute(
                "SELECT * FROM historial_competencias ORDER BY fecha DESC"
            ).fetchall()
            orden = 0
            for t in tabla:
                nombre_p_a = t[1]
                puntuaciones_p_a = t[2]
                fecha = t[3]
                print(f"-----------{fecha}----------------")
                print(f"ganador {nombre_p_a} | puntuacion {puntuaciones_p_a} | ")
                
        elif opciones == 4:
            break
    contador += 1     
conexion.close()#para cerra la base de datos
print("base creada")