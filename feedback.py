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

def buscar_clientes_para_feedback():
    """Busca clientes que ainda não deram feedback."""
    try:
        conn = sqlite3.connect('data/feedback.db')
        cursor = conn.cursor()
        
        # Data limite (7 dias atrás)
        data_limite = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        # Busca clientes sem feedback
        cursor.execute("""
            SELECT c.numero, c.nome, p.id as pedido_id, p.produtos
            FROM clientes c
            JOIN pedidos p ON c.numero = p.numero_cliente
            WHERE p.data_pedido >= ? 
            AND p.status = 'concluido'
            AND NOT EXISTS (
                SELECT 1 FROM feedback f 
                WHERE f.numero_cliente = c.numero 
                AND f.pedido_id = p.id
            )
        """, (data_limite,))
        
        clientes = cursor.fetchall()
        conn.close()
        
        return clientes
        
    except Exception as e:
        logger.error(f"Erro ao buscar clientes para feedback: {e}")
        return []

def solicitar_feedback():
    """Solicita feedback dos clientes recentes."""
    try:
        clientes = buscar_clientes_para_feedback()
        
        for cliente in clientes:
            numero, nome, pedido_id, produtos = cliente
            
            # Monta mensagem personalizada
            mensagem = f"Olá {nome}! Como você avalia sua experiência com os produtos {produtos}? "
            mensagem += "Sua opinião é muito importante para melhorarmos nosso atendimento! 😊"
            
            # Envia mensagem
            resposta = responder_mensagem(numero, mensagem)
            
            # Registra interação no Google Sheets
            registrar_interacao(
                numero_cliente=numero,
                tipo="feedback_solicitado",
                mensagem=mensagem,
                resposta=resposta
            )
            
            logger.info(f"Feedback solicitado para pedido {pedido_id}")
            
    except Exception as e:
        logger.error(f"Erro ao solicitar feedback: {e}")
        raise

def verificar_feedback():
    """Verifica se os feedbacks estão sendo solicitados corretamente."""
    try:
        clientes = buscar_clientes_para_feedback()
        
        if not clientes:
            logger.warning("Nenhum cliente encontrado para solicitar feedback")
            return
            
        logger.info(f"Encontrados {len(clientes)} clientes para solicitar feedback")
        
    except Exception as e:
        logger.error(f"Erro ao verificar feedbacks: {e}")
        raise

if __name__ == "__main__":
    solicitar_feedback()
    verificar_feedback() 
