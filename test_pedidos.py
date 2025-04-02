import unittest
import json
import os
from datetime import datetime
from common.pedidos import GerenciadorPedidos, registrar_rascunho, get_mensagem_confirmacao

class TestGerenciadorPedidos(unittest.TestCase):
    def setUp(self):
        """Configuração antes de cada teste."""
        self.arquivo_teste = "tests/data/pedidos_teste.json"
        self.gerenciador = GerenciadorPedidos(self.arquivo_teste)
        
    def tearDown(self):
        """Limpeza após cada teste."""
        if os.path.exists(self.arquivo_teste):
            os.remove(self.arquivo_teste)
            
    def test_criar_gerenciador(self):
        """Testa a criação do gerenciador de pedidos."""
        self.assertIsInstance(self.gerenciador, GerenciadorPedidos)
        self.assertEqual(self.gerenciador.pedidos, [])
        
    def test_registrar_rascunho(self):
        """Testa o registro de um novo rascunho."""
        rascunho = self.gerenciador.registrar_rascunho(
            numero_cliente="5511999999999",
            produto="Ração Premium",
            quantidade="2 kg"
        )
        
        self.assertIsNotNone(rascunho)
        self.assertEqual(rascunho["numero_cliente"], "5511999999999")
        self.assertEqual(rascunho["produto"], "Ração Premium")
        self.assertEqual(rascunho["quantidade"], "2 kg")
        self.assertEqual(rascunho["status"], "rascunho")
        self.assertIn("data_criacao", rascunho)
        self.assertIn("ultima_atualizacao", rascunho)
        
        # Verifica se foi salvo no arquivo
        self.assertTrue(os.path.exists(self.arquivo_teste))
        with open(self.arquivo_teste, 'r', encoding='utf-8') as f:
            dados = json.load(f)
            self.assertEqual(len(dados), 1)
            
    def test_carregar_pedidos_existentes(self):
        """Testa o carregamento de pedidos existentes."""
        # Cria alguns pedidos de teste
        pedidos_teste = [
            {
                "id": 1,
                "numero_cliente": "5511999999999",
                "produto": "Ração Premium",
                "quantidade": "2 kg",
                "status": "rascunho",
                "data_criacao": datetime.now().isoformat(),
                "ultima_atualizacao": datetime.now().isoformat()
            }
        ]
        
        os.makedirs(os.path.dirname(self.arquivo_teste), exist_ok=True)
        with open(self.arquivo_teste, 'w', encoding='utf-8') as f:
            json.dump(pedidos_teste, f)
            
        # Cria novo gerenciador e verifica se carregou os pedidos
        novo_gerenciador = GerenciadorPedidos(self.arquivo_teste)
        self.assertEqual(len(novo_gerenciador.pedidos), 1)
        self.assertEqual(novo_gerenciador.pedidos[0]["produto"], "Ração Premium")
        
    def test_mensagem_confirmacao(self):
        """Testa a geração da mensagem de confirmação."""
        mensagem = get_mensagem_confirmacao("Ração Premium")
        self.assertIn("Ração Premium", mensagem)
        self.assertIn("😊", mensagem)
        
    def test_registrar_rascunho_interface(self):
        """Testa a interface global de registro de rascunho."""
        rascunho = registrar_rascunho(
            numero_cliente="5511999999999",
            produto="Ração Premium",
            quantidade="2 kg"
        )
        
        self.assertIsNotNone(rascunho)
        self.assertEqual(rascunho["produto"], "Ração Premium")
        
if __name__ == '__main__':
    unittest.main() 