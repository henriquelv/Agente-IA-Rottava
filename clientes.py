import json
import os
from typing import Dict, Optional
from datetime import datetime
from loguru import logger

class GerenciadorClientes:
    def __init__(self, arquivo_clientes: str = 'data/clientes.json'):
        self.arquivo_clientes = arquivo_clientes
        self.clientes = self._carregar_clientes()
        
    def _carregar_clientes(self) -> Dict:
        """
        Carrega os clientes do arquivo JSON ou cria um novo se não existir.
        """
        try:
            # Cria o diretório data se não existir
            os.makedirs(os.path.dirname(self.arquivo_clientes), exist_ok=True)
            
            if os.path.exists(self.arquivo_clientes):
                with open(self.arquivo_clientes, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return {}
        except Exception as e:
            logger.error(f"Erro ao carregar clientes: {e}")
            return {}
            
    def _salvar_clientes(self) -> None:
        """
        Salva os clientes no arquivo JSON.
        """
        try:
            with open(self.arquivo_clientes, 'w', encoding='utf-8') as f:
                json.dump(self.clientes, f, ensure_ascii=False, indent=4)
        except Exception as e:
            logger.error(f"Erro ao salvar clientes: {e}")
            
    def registrar_cliente(self, numero: str, nome: str = "") -> None:
        """
        Registra um novo cliente ou atualiza um existente.
        
        Args:
            numero (str): Número de telefone do cliente
            nome (str, optional): Nome do cliente
        """
        try:
            # Formata o número (remove caracteres não numéricos)
            numero = ''.join(filter(str.isdigit, numero))
            
            # Se o cliente já existe, atualiza apenas se o nome for diferente
            if numero in self.clientes:
                if nome and self.clientes[numero]['nome'] != nome:
                    self.clientes[numero]['nome'] = nome
                    self.clientes[numero]['ultima_atualizacao'] = datetime.now().isoformat()
                self.clientes[numero]['ultima_interacao'] = datetime.now().isoformat()
            else:
                # Registra novo cliente
                self.clientes[numero] = {
                    'nome': nome,
                    'data_registro': datetime.now().isoformat(),
                    'ultima_interacao': datetime.now().isoformat(),
                    'total_interacoes': 1
                }
            
            self._salvar_clientes()
            logger.info(f"Cliente {numero} registrado/atualizado com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao registrar cliente {numero}: {e}")
            
    def obter_cliente(self, numero: str) -> Optional[Dict]:
        """
        Obtém informações de um cliente pelo número.
        
        Args:
            numero (str): Número de telefone do cliente
            
        Returns:
            Optional[Dict]: Dicionário com informações do cliente ou None se não encontrado
        """
        try:
            # Formata o número
            numero = ''.join(filter(str.isdigit, numero))
            
            if numero in self.clientes:
                # Atualiza última interação
                self.clientes[numero]['ultima_interacao'] = datetime.now().isoformat()
                self.clientes[numero]['total_interacoes'] += 1
                self._salvar_clientes()
                return self.clientes[numero]
            return None
            
        except Exception as e:
            logger.error(f"Erro ao obter cliente {numero}: {e}")
            return None
            
    def get_saudacao_personalizada(self, numero: str) -> str:
        """
        Gera uma saudação personalizada para o cliente.
        
        Args:
            numero (str): Número de telefone do cliente
            
        Returns:
            str: Saudação personalizada
        """
        cliente = self.obter_cliente(numero)
        if cliente and cliente['nome']:
            return f"Olá novamente, {cliente['nome']}! Que bom te ver por aqui 🐾"
        return "Olá! Como posso ajudar você hoje? 🐾"

# Instância global do gerenciador
gerenciador_clientes = GerenciadorClientes()

# Funções de interface para uso em outros módulos
def registrar_cliente(numero: str, nome: str = "") -> None:
    gerenciador_clientes.registrar_cliente(numero, nome)

def obter_cliente(numero: str) -> Optional[Dict]:
    return gerenciador_clientes.obter_cliente(numero)

def get_saudacao_personalizada(numero: str) -> str:
    return gerenciador_clientes.get_saudacao_personalizada(numero) 