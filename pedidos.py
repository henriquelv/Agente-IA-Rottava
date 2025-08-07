import json
import os
from datetime import datetime
import logging
import re
from notificacoes import notificar_novo_pedido

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ValidacaoErro(Exception):
    """Exceção para erros de validação."""
    pass

class GerenciadorPedidos:
    def __init__(self, arquivo_pedidos: str = "data/pedidos.json"):
        self.arquivo_pedidos = arquivo_pedidos
        self.pedidos = self._carregar_pedidos()
        
    def _carregar_pedidos(self) -> list:
        """Carrega os pedidos do arquivo JSON."""
        try:
            if os.path.exists(self.arquivo_pedidos):
                with open(self.arquivo_pedidos, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logger.error(f"Erro ao carregar pedidos: {e}")
            return []
            
    def _salvar_pedidos(self) -> bool:
        """Salva os pedidos no arquivo JSON."""
        try:
            os.makedirs(os.path.dirname(self.arquivo_pedidos), exist_ok=True)
            with open(self.arquivo_pedidos, 'w', encoding='utf-8') as f:
                json.dump(self.pedidos, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"Erro ao salvar pedidos: {e}")
            return False
            
    def _validar_numero_cliente(self, numero: str) -> str:
        """
        Valida e formata o número do cliente.
        
        Args:
            numero (str): Número do cliente
            
        Returns:
            str: Número formatado
            
        Raises:
            ValidacaoErro: Se o número for inválido
        """
        # Remove caracteres não numéricos
        numero = re.sub(r"\D", "", numero)

        # Verifica comprimento considerando DDI opcional
        if numero.startswith("55"):
            local_len = len(numero) - 2
        else:
            local_len = len(numero)

        if not (10 <= local_len <= 11):
            raise ValidacaoErro("Número de telefone inválido")

        # Adiciona DDI se não tiver
        if not numero.startswith("55"):
            numero = "55" + numero

        return numero
        
    def _validar_produto(self, produto: str) -> str:
        """
        Valida o nome do produto.
        
        Args:
            produto (str): Nome do produto
            
        Returns:
            str: Nome do produto validado
            
        Raises:
            ValidacaoErro: Se o produto for inválido
        """
        produto = produto.strip()
        if not produto or len(produto) < 3:
            raise ValidacaoErro("Nome do produto inválido")
        return produto
        
    def _validar_quantidade(self, quantidade: str) -> str:
        """
        Valida a quantidade solicitada.
        
        Args:
            quantidade (str): Quantidade solicitada
            
        Returns:
            str: Quantidade validada
            
        Raises:
            ValidacaoErro: Se a quantidade for inválida
        """
        quantidade = quantidade.strip()
        
        # Padrões válidos: número + unidade
        padroes = [
            r"^\d+(?:\.\d+)?\s*(?:unidades?|pct|pacotes?)$",
            r"^\d+(?:\.\d+)?\s*(?:kg|kilos?)$",
            r"^\d+(?:\.\d+)?\s*(?:g|gramas?)$",
            r"^\d+(?:\.\d+)?\s*(?:l|litros?)$"
        ]
        
        if not any(re.match(padrao, quantidade.lower()) for padrao in padroes):
            raise ValidacaoErro("Formato de quantidade inválido")
            
        return quantidade
            
    def registrar_rascunho(self, numero_cliente: str, produto: str, quantidade: str) -> dict:
        """
        Registra um novo rascunho de pedido.
        
        Args:
            numero_cliente (str): Número do cliente
            produto (str): Nome do produto
            quantidade (str): Quantidade solicitada
            
        Returns:
            dict: Dados do rascunho registrado ou None em caso de erro
            
        Raises:
            ValidacaoErro: Se os dados forem inválidos
        """
        try:
            # Valida os dados
            numero_cliente = self._validar_numero_cliente(numero_cliente)
            produto = self._validar_produto(produto)
            quantidade = self._validar_quantidade(quantidade)
            
            rascunho = {
                "id": len(self.pedidos) + 1,
                "numero_cliente": numero_cliente,
                "produto": produto,
                "quantidade": quantidade,
                "status": "rascunho",
                "data_criacao": datetime.now().isoformat(),
                "ultima_atualizacao": datetime.now().isoformat()
            }
            
            self.pedidos.append(rascunho)
            if self._salvar_pedidos():
                logger.info(f"Rascunho de pedido registrado: {rascunho}")
                
                # Envia notificação para a equipe
                notificar_novo_pedido(rascunho)
                
                return rascunho
            return None
            
        except ValidacaoErro as e:
            logger.error(f"Erro de validação ao registrar rascunho: {e}")
            raise
        except Exception as e:
            logger.error(f"Erro ao registrar rascunho: {e}")
            return None

def get_mensagem_confirmacao(produto: str) -> str:
    """
    Gera uma mensagem de confirmação para o cliente.
    
    Args:
        produto (str): Nome do produto
        
    Returns:
        str: Mensagem de confirmação
    """
    return f"Ótimo! Registrei seu interesse no {produto}. Em breve entraremos em contato para finalizar seu pedido. 😊"

# Instância global do gerenciador
_gerenciador = GerenciadorPedidos()

def registrar_rascunho(numero_cliente: str, produto: str, quantidade: str) -> dict:
    """Interface para registrar um novo rascunho de pedido."""
    return _gerenciador.registrar_rascunho(numero_cliente, produto, quantidade) 
