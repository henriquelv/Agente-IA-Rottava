import unittest
from common.utils import detectar_intencao_compra, extrair_quantidade

class TestUtils(unittest.TestCase):
    def test_detectar_intencao_compra(self):
        """Testa a detecção de intenção de compra."""
        # Casos positivos
        self.assertTrue(detectar_intencao_compra("Quero comprar ração"))
        self.assertTrue(detectar_intencao_compra("Gostei desse produto"))
        self.assertTrue(detectar_intencao_compra("Vou levar 2 unidades"))
        self.assertTrue(detectar_intencao_compra("Quanto custa?"))
        
        # Casos negativos
        self.assertFalse(detectar_intencao_compra("Bom dia"))
        self.assertFalse(detectar_intencao_compra("Obrigado"))
        self.assertFalse(detectar_intencao_compra("Tem horário de funcionamento?"))
        
    def test_extrair_quantidade(self):
        """Testa a extração de quantidade da mensagem."""
        # Testes com diferentes formatos
        self.assertEqual(extrair_quantidade("Quero 2 unidades"), "2 unidades")
        self.assertEqual(extrair_quantidade("Vou levar 1 kg"), "1 kg")
        self.assertEqual(extrair_quantidade("Preciso de 500g"), "500 g")
        self.assertEqual(extrair_quantidade("2 litros por favor"), "2 l")
        
        # Testes com variações de escrita
        self.assertEqual(extrair_quantidade("2 pacotes"), "2 pacotes")
        self.assertEqual(extrair_quantidade("3 kilos"), "3 kg")
        self.assertEqual(extrair_quantidade("1.5 kg"), "1.5 kg")
        
        # Caso sem quantidade especificada
        self.assertEqual(extrair_quantidade("Quero comprar"), "1 unidade")
        self.assertEqual(extrair_quantidade("Gostei do produto"), "1 unidade")
        
        # Casos com múltiplas quantidades (pega a primeira)
        self.assertEqual(extrair_quantidade("2 kg de ração e 1 kg de petisco"), "2 kg")
        
if __name__ == '__main__':
    unittest.main() 