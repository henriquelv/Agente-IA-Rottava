import os
import sqlite3
from datetime import datetime, timedelta

try:
    from loguru import logger
except Exception:  # pragma: no cover - logger opcional
    import logging
    logger = logging.getLogger(__name__)

from utils import responder_mensagem
from integracoes_google import registrar_interacao

def buscar_pedidos_recentes():
    """Busca pedidos dos últimos 7 dias."""
    try:
        conn = sqlite3.connect('data/pedidos.db')
        cursor = conn.cursor()
        
        # Data limite (7 dias atrás)
        data_limite = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        # Busca pedidos
        cursor.execute("""
            SELECT id, numero_cliente, produtos, data_pedido 
            FROM pedidos 
            WHERE data_pedido >= ? AND status = 'concluido'
        """, (data_limite,))
        
        pedidos = cursor.fetchall()
        conn.close()
        
        return pedidos
        
    except Exception as e:
        logger.error(f"Erro ao buscar pedidos: {e}")
        return []

def enviar_followup():
    """Envia mensagens de follow-up para clientes recentes."""
    try:
        pedidos = buscar_pedidos_recentes()
        
        for pedido in pedidos:
            id_pedido, numero_cliente, produtos, data_pedido = pedido
            
            # Monta mensagem personalizada
            mensagem = f"Olá! Como está o seu pet com os produtos {produtos}? "
            mensagem += "Estamos aqui para ajudar se precisar de mais alguma coisa!"
            
            # Envia mensagem
            resposta = responder_mensagem(numero_cliente, mensagem)
            
            # Registra interação no Google Sheets
            registrar_interacao(
                numero_cliente=numero_cliente,
                tipo="followup",
                mensagem=mensagem,
                resposta=resposta
            )
            
            logger.info(f"Follow-up enviado para pedido {id_pedido}")
            
    except Exception as e:
        logger.error(f"Erro ao enviar follow-up: {e}")
        raise

def verificar_followups():
    """Verifica se os follow-ups estão sendo enviados corretamente."""
    try:
        pedidos = buscar_pedidos_recentes()
        
        if not pedidos:
            logger.warning("Nenhum pedido recente encontrado para follow-up")
            return
            
        logger.info(f"Encontrados {len(pedidos)} pedidos para follow-up")
        
    except Exception as e:
        logger.error(f"Erro ao verificar follow-ups: {e}")
        raise

if __name__ == "__main__":
    enviar_followup()
    verificar_followups() 
