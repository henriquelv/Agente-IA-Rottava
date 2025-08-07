import sqlite3
from datetime import datetime, timedelta
from typing import Optional, Dict

try:
    from loguru import logger
except Exception:  # pragma: no cover
    import logging
    logger = logging.getLogger(__name__)

try:
    from whatsapp_bot.service import enviar_mensagem
except Exception:  # pragma: no cover - dependência opcional
    def enviar_mensagem(*args, **kwargs):
        return False

from integracoes_google import google_sheets

def criar_banco_feedback() -> None:
    """Cria o banco de dados de feedback se não existir."""
    try:
        conn = sqlite3.connect('data/feedback.db')
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedbacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_cliente TEXT NOT NULL,
                nota INTEGER NOT NULL,
                comentario TEXT,
                data TEXT NOT NULL,
                produto TEXT,
                atendimento_id TEXT
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info("Banco de feedback criado/verificado com sucesso")
        
    except Exception as e:
        logger.error(f"Erro ao criar banco de feedback: {e}")
        raise

def solicitar_feedback(numero_cliente: str, produto: str = "") -> bool:
    """
    Envia mensagem solicitando feedback ao cliente.
    
    Args:
        numero_cliente (str): Número do cliente
        produto (str): Nome do produto (opcional)
        
    Returns:
        bool: True se enviou com sucesso
    """
    try:
        # Monta mensagem personalizada
        mensagem = (
            "De 0 a 10, como você avalia nosso atendimento?\n"
            "Sua opinião nos ajuda a melhorar 🐶✨\n\n"
            "Responda com um número de 0 a 10."
        )
        
        # Envia via WhatsApp
        enviado = enviar_mensagem(numero_cliente, mensagem)
        
        if enviado:
            logger.info(f"Feedback solicitado para {numero_cliente}")
            return True
            
        return False
        
    except Exception as e:
        logger.error(f"Erro ao solicitar feedback: {e}")
        return False

def registrar_feedback(
    numero_cliente: str,
    nota: int,
    comentario: str = "",
    produto: str = "",
    atendimento_id: str = ""
) -> bool:
    """
    Registra o feedback do cliente.
    
    Args:
        numero_cliente (str): Número do cliente
        nota (int): Nota de 0 a 10
        comentario (str): Comentário do cliente
        produto (str): Nome do produto (opcional)
        atendimento_id (str): ID do atendimento (opcional)
        
    Returns:
        bool: True se registrou com sucesso
    """
    try:
        # Valida nota
        if not 0 <= nota <= 10:
            logger.error(f"Nota inválida: {nota}")
            return False
            
        conn = sqlite3.connect('data/feedback.db')
        cursor = conn.cursor()
        
        # Insere no banco
        cursor.execute("""
            INSERT INTO feedbacks (
                numero_cliente, nota, comentario, data, produto, atendimento_id
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            numero_cliente,
            nota,
            comentario,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            produto,
            atendimento_id
        ))
        
        conn.commit()
        conn.close()
        
        # Registra no Google Sheets
        if google_sheets:
            google_sheets.registrar_feedback(
                cliente={'numero': numero_cliente},
                nota=nota,
                comentario=comentario
            )
        
        logger.info(f"Feedback registrado com sucesso para {numero_cliente}")
        return True
        
    except Exception as e:
        logger.error(f"Erro ao registrar feedback: {e}")
        return False

def verificar_feedback_pendente(numero_cliente: str) -> bool:
    """
    Verifica se já existe um feedback pendente para o cliente.
    
    Args:
        numero_cliente (str): Número do cliente
        
    Returns:
        bool: True se já existe feedback pendente
    """
    try:
        conn = sqlite3.connect('data/feedback.db')
        cursor = conn.cursor()
        
        # Busca feedbacks das últimas 24h
        data_limite = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute("""
            SELECT COUNT(*) FROM feedbacks
            WHERE numero_cliente = ? AND data > ?
        """, (numero_cliente, data_limite))
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count > 0
        
    except Exception as e:
        logger.error(f"Erro ao verificar feedback pendente: {e}")
        return False

def processar_resposta_feedback(numero_cliente: str, mensagem: str) -> bool:
    """
    Processa a resposta do cliente ao pedido de feedback.
    
    Args:
        numero_cliente (str): Número do cliente
        mensagem (str): Mensagem com o feedback
        
    Returns:
        bool: True se processou com sucesso
    """
    try:
        # Tenta extrair a nota
        try:
            nota = int(mensagem.strip())
        except ValueError:
            # Se não for número, salva como comentário
            return registrar_feedback(
                numero_cliente=numero_cliente,
                nota=0,
                comentario=mensagem
            )
            
        # Valida nota
        if not 0 <= nota <= 10:
            return False
            
        # Registra feedback
        return registrar_feedback(
            numero_cliente=numero_cliente,
            nota=nota
        )
        
    except Exception as e:
        logger.error(f"Erro ao processar resposta de feedback: {e}")
        return False

