import os
import logging
from datetime import datetime
from typing import Optional

try:
    import requests
except Exception:  # pragma: no cover - dependencia opcional
    requests = None

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - fallback
    def load_dotenv(*args, **kwargs):
        return False

# Carrega variáveis de ambiente
load_dotenv()

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Notificador:
    def __init__(self):
        """Inicializa o notificador com as configurações do ambiente."""
        self.webhook_url = os.getenv('TEAMS_WEBHOOK_URL')
        self.enabled = bool(self.webhook_url)
        
    def notificar_novo_pedido(self, pedido: dict) -> bool:
        """
        Envia notificação para o Teams sobre um novo pedido.
        
        Args:
            pedido (dict): Dados do pedido
            
        Returns:
            bool: True se a notificação foi enviada com sucesso
        """
        if not self.enabled or requests is None:
            logger.warning("Webhook URL não configurada ou biblioteca requests ausente. Notificações desabilitadas.")
            return False
            
        try:
            # Formata a mensagem
            mensagem = {
                "type": "message",
                "attachments": [
                    {
                        "contentType": "application/vnd.microsoft.card.adaptive",
                        "content": {
                            "type": "AdaptiveCard",
                            "version": "1.0",
                            "body": [
                                {
                                    "type": "TextBlock",
                                    "size": "Large",
                                    "weight": "Bolder",
                                    "text": "🛍️ Novo Pedido Recebido!"
                                },
                                {
                                    "type": "TextBlock",
                                    "text": f"**Cliente:** {pedido['numero_cliente']}"
                                },
                                {
                                    "type": "TextBlock",
                                    "text": f"**Produto:** {pedido['produto']}"
                                },
                                {
                                    "type": "TextBlock",
                                    "text": f"**Quantidade:** {pedido['quantidade']}"
                                },
                                {
                                    "type": "TextBlock",
                                    "text": f"**Data:** {datetime.fromisoformat(pedido['data_criacao']).strftime('%d/%m/%Y %H:%M')}"
                                }
                            ],
                            "actions": [
                                {
                                    "type": "Action.OpenUrl",
                                    "title": "Ver Pedido",
                                    "url": os.getenv('ADMIN_URL', 'http://localhost:5000')
                                }
                            ]
                        }
                    }
                ]
            }
            
            # Envia a notificação
            response = requests.post(
                self.webhook_url,
                json=mensagem,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                logger.info(f"Notificação enviada com sucesso para o pedido #{pedido['id']}")
                return True
            else:
                logger.error(f"Erro ao enviar notificação: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Erro ao enviar notificação: {e}")
            return False

# Instância global do notificador
_notificador = Notificador()

def notificar_novo_pedido(pedido: dict) -> bool:
    """Interface para enviar notificação de novo pedido."""
    return _notificador.notificar_novo_pedido(pedido) 
