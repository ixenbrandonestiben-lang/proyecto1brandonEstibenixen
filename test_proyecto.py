import tempfile
import unittest
from pathlib import Path

from proyecto import (
    actualizar_elemento,
    agregar_elemento,
    buscar_elementos,
    cargar_datos,
    eliminar_elemento,
    filtrar_tipo,
    guardar_datos,
)


class InventarioTests(unittest.TestCase):
    def setUp(self):
        self.directorio = tempfile.TemporaryDirectory()
        self.ruta = Path(self.directorio.name) / "inventario.json"

    def tearDown(self):
        self.directorio.cleanup()

    def test_loads_missing_file_and_persists_items(self):
        self.assertEqual(cargar_datos(self.ruta), [])
        datos = agregar_elemento([], "Película", "Cinta", "Dirección", "Drama", 8)
        guardar_datos(datos, self.ruta)
        self.assertEqual(cargar_datos(self.ruta), datos)

    def test_search_filter_and_delete(self):
        datos = agregar_elemento([], "Libro", "Cien años", "Márquez", "Novela", 9)
        datos = agregar_elemento(datos, "Música", "Canción", "Artista", "Pop", 7)
        self.assertEqual(len(buscar_elementos(datos, "autor", "MÁRQUEZ")), 1)
        self.assertEqual(len(filtrar_tipo(datos, "Libro")), 1)
        datos = actualizar_elemento(datos, 1, "titulo", "Cien años de soledad")
        self.assertEqual(datos[0]["titulo"], "Cien años de soledad")
        self.assertEqual(len(eliminar_elemento(datos, 1)), 1)

    def test_rejects_bad_data(self):
        with self.assertRaises(ValueError):
            agregar_elemento([], "Libro", "", "Autor", "Género", 5)
        with self.assertRaises(ValueError):
            agregar_elemento([], "Libro", "Título", "Autor", "Género", 15)


if __name__ == "__main__":
    unittest.main()
