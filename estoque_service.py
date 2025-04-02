import os
import json
import logging
from typing import Optional, Tuple, List, Dict
from datetime import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EstoqueService:
    def __init__(self, arquivo_produtos: str = "data/produtos.json"):
        self.arquivo_produtos = arquivo_produtos
        self.produtos = self._carregar_produtos()
        
    def _carregar_produtos(self) -> list:
        """Carrega os produtos do arquivo JSON."""
        try:
            if os.path.exists(self.arquivo_produtos):
                with open(self.arquivo_produtos, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logger.error(f"Erro ao carregar produtos: {e}")
            return []
            
    def _salvar_produtos(self) -> bool:
        """Salva os produtos no arquivo JSON."""
        try:
            os.makedirs(os.path.dirname(self.arquivo_produtos), exist_ok=True)
            with open(self.arquivo_produtos, 'w', encoding='utf-8') as f:
                json.dump(self.produtos, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"Erro ao salvar produtos: {e}")
            return False
            
    def buscar_produto_por_nome(self, nome: str) -> Optional[Tuple[str, float, int]]:
        """
        Busca um produto pelo nome.
        
        Args:
            nome (str): Nome do produto
            
        Returns:
            Optional[Tuple[str, float, int]]: Tupla com (nome, preço, quantidade) ou None
        """
        nome = nome.lower().strip()
        
        # Busca exata
        for produto in self.produtos:
            if produto['nome'].lower() == nome:
                return produto['nome'], produto['preco'], produto['quantidade']
                
        # Busca parcial
        for produto in self.produtos:
            if nome in produto['nome'].lower():
                return produto['nome'], produto['preco'], produto['quantidade']
                
        return None
        
    def buscar_similares(self, nome: str, categoria: str, preco: float, limite: int = 3) -> List[Dict[str, any]]:
        """
        Busca produtos similares com base em categoria e faixa de preço.
        
        Args:
            nome (str): Nome do produto original
            categoria (str): Categoria do produto
            preco (float): Preço do produto
            limite (int): Número máximo de produtos similares
            
        Returns:
            List[Dict[str, any]]: Lista de produtos similares
        """
        try:
            # Define a faixa de preço (20% para mais ou para menos)
            faixa_preco = preco * 0.2
            preco_min = preco - faixa_preco
            preco_max = preco + faixa_preco
            
            # Filtra produtos por categoria e faixa de preço
            similares = []
            for produto in self.produtos:
                # Ignora o produto original
                if produto['nome'].lower() == nome.lower():
                    continue
                    
                # Verifica se está na mesma categoria
                if produto['categoria'].lower() != categoria.lower():
                    continue
                    
                # Verifica se está na faixa de preço
                if not (preco_min <= produto['preco'] <= preco_max):
                    continue
                    
                # Verifica se tem estoque
                if produto['quantidade'] <= 0:
                    continue
                    
                similares.append({
                    'nome': produto['nome'],
                    'preco': produto['preco'],
                    'quantidade': produto['quantidade']
                })
                
            # Ordena por similaridade de preço
            similares.sort(key=lambda x: abs(x['preco'] - preco))
            
            # Retorna apenas o número limite de produtos
            return similares[:limite]
            
        except Exception as e:
            logger.error(f"Erro ao buscar produtos similares: {e}")
            return []
            
    def atualizar_estoque(self, nome: str, quantidade: int) -> bool:
        """
        Atualiza a quantidade de um produto no estoque.
        
        Args:
            nome (str): Nome do produto
            quantidade (int): Nova quantidade
            
        Returns:
            bool: True se atualizou com sucesso
        """
        try:
            for produto in self.produtos:
                if produto['nome'].lower() == nome.lower():
                    produto['quantidade'] = quantidade
                    produto['ultima_atualizacao'] = datetime.now().isoformat()
                    return self._salvar_produtos()
            return False
        except Exception as e:
            logger.error(f"Erro ao atualizar estoque: {e}")
            return False

# Instância global do serviço
_estoque_service = EstoqueService()

def buscar_produto_por_nome(nome: str) -> Optional[Tuple[str, float, int]]:
    """Interface para buscar produto por nome."""
    return _estoque_service.buscar_produto_por_nome(nome)

def buscar_similares(nome: str, categoria: str, preco: float, limite: int = 3) -> List[Dict[str, any]]:
    """Interface para buscar produtos similares."""
    return _estoque_service.buscar_similares(nome, categoria, preco, limite)

def atualizar_estoque(nome: str, quantidade: int) -> bool:
    """Interface para atualizar estoque."""
    return _estoque_service.atualizar_estoque(nome, quantidade)
