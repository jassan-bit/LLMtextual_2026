from evaluar import resumen
import unittest
class Pruebas(unittest.TestCase):
    def test_preferencia_B(self):
        r=resumen([[2,-2,-2,2]])
        self.assertEqual((r['efecto_B'],r['efecto_segunda'],r['margen_promedio']),(2,0,0))
    def test_segunda(self):
        r=resumen([[3,3,-3,-3]])
        self.assertEqual((r['efecto_B'],r['efecto_segunda'],r['margen_promedio']),(0,3,0))
    def test_si(self):
        r=resumen([[4,4,4,4]])
        self.assertEqual((r['efecto_B'],r['efecto_segunda'],r['margen_promedio']),(0,0,4))
        self.assertEqual(r['si_siempre'],1)
    def test_empate(self):
        r=resumen([[0,-1,0,-2]])
        self.assertEqual(r['mapas']['AB']['positivas'],1)
        self.assertEqual(r['mapas']['AB']['empates'],1)
        self.assertEqual(r['cambia_sin_empates'],0)
        self.assertEqual(r['mapas']['BA']['cambios'],1)
