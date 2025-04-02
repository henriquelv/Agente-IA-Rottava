import os
import logging
from datetime import datetime
from typing import Optional

# Configuração do logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def registrar_fallback(numero: str, mensagem: str) -> None:
    """
    Registra mensagens que precisaram de fallback para IA.
    
    Args:
        numero (str): Número do cliente
        mensagem (str): Mensagem original do cliente
    """
    try:
        # Cria diretório de logs se não existir
        os.makedirs("logs", exist_ok=True)
        
        # Formata data e hora
        data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Registra no arquivo de log
        with open("logs/fallback.log", "a", encoding="utf-8") as f:
            f.write(f"[{data}] {numero} -> {mensagem}\n")
            
        # Registra também no log do sistema
        logger.info(f"Fallback registrado para cliente {numero}")
        
    except Exception as e:
        logger.error(f"Erro ao registrar fallback: {e}")
        
def registrar_interacao(numero: str, mensagem: str, resposta: str, sucesso: bool = True) -> None:
    """
    Registra todas as interações do agente.
    
    Args:
        numero (str): Número do cliente
        mensagem (str): Mensagem do cliente
        resposta (str): Resposta do agente
        sucesso (bool): Se a interação foi bem sucedida
    """
    try:
        # Cria diretório de logs se não existir
        os.makedirs("logs", exist_ok=True)
        
        # Formata data e hora
        data = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Status da interação
        status = "SUCESSO" if sucesso else "FALHA"
        
        # Registra no arquivo de log
        with open("logs/interacoes.log", "a", encoding="utf-8") as f:
            f.write(f"[{data}] {status} - {numero}\n")
            f.write(f"Mensagem: {mensagem}\n")
            f.write(f"Resposta: {resposta}\n")
            f.write("-" * 50 + "\n")
            
        # Registra também no log do sistema
        logger.info(f"Interação registrada para cliente {numero} - {status}")
        
    except Exception as e:
        logger.error(f"Erro ao registrar interação: {e}")
