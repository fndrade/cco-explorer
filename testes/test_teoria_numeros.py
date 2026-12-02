
import unittest

from teoria_numeros import (
    criar_classes_modulares,
    validar_particao,
    casa_dos_pombos,
    analisar_classes
)


class TestTeoriaNumeros(unittest.TestCase):

    # Dados fictícios para testar as funções.
    segmentos = [
        {"id": 0, "comprimento": 2.5, "raio": 0.8},
        {"id": 1, "comprimento": 3.2, "raio": 0.6},
        {"id": 2, "comprimento": 1.9, "raio": 0.9},
        {"id": 7, "comprimento": 4.0, "raio": 0.7},
        {"id": 8, "comprimento": 2.0, "raio": 0.5},
        {"id": 14, "comprimento": 3.0, "raio": 1.0}
    ]

    def test_criar_classes(self):
        classes = criar_classes_modulares(self.segmentos)

        self.assertEqual(len(classes[0]), 3)
        self.assertEqual(len(classes[1]), 2)
        self.assertEqual(len(classes[2]), 1)

    def test_validar_particao(self):
        classes = criar_classes_modulares(self.segmentos)

        resultado = validar_particao(classes, self.segmentos)

        self.assertTrue(resultado)

    def test_casa_dos_pombos(self):
        resultado = casa_dos_pombos(255, 7)

        self.assertEqual(resultado, 37)

    def test_analisar_classes(self):
        classes = criar_classes_modulares(self.segmentos)

        resultados = analisar_classes(classes)

        self.assertEqual(resultados[0]["quantidade"], 3)
        self.assertAlmostEqual(
            resultados[0]["comprimento_medio"], 3.1666666667
        )


if __name__ == "__main__":
    unittest.main()
