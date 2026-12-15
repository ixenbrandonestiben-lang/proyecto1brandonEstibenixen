import json
import math
from pathlib import Path


ARCHIVO = Path(__file__).with_name("inventario.json")
TIPOS = {"1": "Libro", "2": "Película", "3": "Música"}


def cargar_datos(ruta=ARCHIVO):
    try:
        with Path(ruta).open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as error:
        raise ValueError(f"{Path(ruta).name} no contiene JSON válido.") from error
    if not isinstance(datos, list):
        raise ValueError("El inventario debe ser una lista.")
    return datos


def guardar_datos(coleccion, ruta=ARCHIVO):
    if not isinstance(coleccion, list):
        raise ValueError("El inventario debe ser una lista.")
    with Path(ruta).open("w", encoding="utf-8") as archivo:
        json.dump(coleccion, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")


def agregar_elemento(coleccion, tipo, titulo, autor, genero, valoracion):
    if tipo not in TIPOS.values():
        raise ValueError("El tipo debe ser Libro, Película o Música.")
    campos = {"titulo": titulo, "autor": autor, "genero": genero}
    for campo, valor in campos.items():
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"El campo {campo} es obligatorio.")
    try:
        puntuacion = float(valoracion)
    except (TypeError, ValueError) as error:
        raise ValueError("La valoración debe estar entre 0 y 10.") from error
    if not math.isfinite(puntuacion) or not 0 <= puntuacion <= 10:
        raise ValueError("La valoración debe estar entre 0 y 10.")
    item = {
        "tipo": tipo,
        "titulo": titulo.strip(),
        "autor": autor.strip(),
        "genero": genero.strip(),
        "valoracion": puntuacion,
    }
    return [*coleccion, item]


def filtrar_tipo(coleccion, tipo):
    if tipo not in TIPOS.values():
        raise ValueError("Tipo de elemento no válido.")
    categorias = {
        "libro": "Libro", "peliculas": "Película", "película": "Película",
        "musiaca": "Música", "musica": "Música", "música": "Música",
    }
    return [
        item for item in coleccion
        if categorias.get(str(item.get("tipo", "")).casefold(), item.get("tipo")) == tipo
    ]


def buscar_elementos(coleccion, campo, texto):
    if campo not in {"titulo", "autor", "genero"} or not isinstance(texto, str) or not texto.strip():
        raise ValueError("Indica un campo y un criterio de búsqueda válidos.")
    consulta = texto.strip().casefold()
    return [item for item in coleccion if consulta in str(item.get(campo, "")).casefold()]


def actualizar_elemento(coleccion, numero, campo, valor):
    if not isinstance(numero, int) or numero < 1 or numero > len(coleccion):
        raise ValueError("El número de elemento no existe.")
    if campo not in {"titulo", "autor", "genero", "valoracion"}:
        raise ValueError("Campo de actualización no válido.")
    actualizado = dict(coleccion[numero - 1])
    if campo == "valoracion":
        try:
            puntuacion = float(valor)
        except (TypeError, ValueError) as error:
            raise ValueError("La valoración debe estar entre 0 y 10.") from error
        if not math.isfinite(puntuacion) or not 0 <= puntuacion <= 10:
            raise ValueError("La valoración debe estar entre 0 y 10.")
        actualizado[campo] = puntuacion
    elif not isinstance(valor, str) or not valor.strip():
        raise ValueError("El nuevo valor no puede estar vacío.")
    else:
        actualizado[campo] = valor.strip()
    return [
        actualizado if posicion == numero - 1 else item
        for posicion, item in enumerate(coleccion)
    ]


def eliminar_elemento(coleccion, numero):
    if not isinstance(numero, int) or numero < 1 or numero > len(coleccion):
        raise ValueError("El número de elemento no existe.")
    return [item for posicion, item in enumerate(coleccion, start=1) if posicion != numero]


def mostrar(coleccion):
    if not coleccion:
        print("El inventario está vacío.")
        return
    for numero, item in enumerate(coleccion, start=1):
        print(
            f"{numero}. {item['tipo']}: {item['titulo']} — {item['autor']} "
            f"({item['genero']}) | Valoración: {item['valoracion']}"
        )


def main(input_fn=input, print_fn=print):
    while True:
        print_fn("\nInventario de colecciones")
        print_fn("1. Añadir  2. Listar  3. Buscar  4. Filtrar por tipo")
        print_fn("5. Editar  6. Eliminar  7. Salir")
        opcion = input_fn("Opción: ").strip()
        try:
            coleccion = cargar_datos()
            if opcion == "1":
                print_fn("1. Libro  2. Película  3. Música")
                tipo = TIPOS.get(input_fn("Tipo: ").strip())
                if tipo is None:
                    raise ValueError("Tipo de elemento no válido.")
                coleccion = agregar_elemento(
                    coleccion, tipo, input_fn("Título: "), input_fn("Autor/artista: "),
                    input_fn("Género: "), input_fn("Valoración (0-10): ")
                )
                guardar_datos(coleccion)
                print_fn("Elemento guardado.")
            elif opcion == "2":
                mostrar(coleccion)
            elif opcion == "3":
                print_fn("1. Título  2. Autor/artista  3. Género")
                campo = {"1": "titulo", "2": "autor", "3": "genero"}.get(input_fn("Campo: ").strip())
                if campo is None:
                    raise ValueError("Campo de búsqueda no válido.")
                mostrar(buscar_elementos(coleccion, campo, input_fn("Texto a buscar: ")))
            elif opcion == "4":
                print_fn("1. Libro  2. Película  3. Música")
                tipo = TIPOS.get(input_fn("Tipo: ").strip())
                if tipo is None:
                    raise ValueError("Tipo de elemento no válido.")
                mostrar(filtrar_tipo(coleccion, tipo))
            elif opcion == "5":
                mostrar(coleccion)
                numero = int(input_fn("Número del elemento: "))
                print_fn("1. Título  2. Autor/artista  3. Género  4. Valoración")
                campo = {
                    "1": "titulo", "2": "autor", "3": "genero", "4": "valoracion"
                }.get(input_fn("Campo: ").strip())
                if campo is None:
                    raise ValueError("Campo de actualización no válido.")
                coleccion = actualizar_elemento(
                    coleccion, numero, campo, input_fn("Nuevo valor: ")
                )
                guardar_datos(coleccion)
                print_fn("Elemento actualizado.")
            elif opcion == "6":
                mostrar(coleccion)
                coleccion = eliminar_elemento(coleccion, int(input_fn("Número del elemento: ")))
                guardar_datos(coleccion)
                print_fn("Elemento eliminado.")
            elif opcion == "7":
                return
            else:
                print_fn("Opción inválida. Elige un número del 1 al 7.")
        except (ValueError, OSError) as error:
            print_fn(f"No se pudo completar la operación: {error}")


if __name__ == "__main__":
    main()
