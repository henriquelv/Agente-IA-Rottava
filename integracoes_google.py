import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from typing import Dict, Optional
from loguru import logger

# Configuração do escopo
SCOPES = [
    'https://spreadsheets.google.com/feeds',
    'https://www.googleapis.com/auth/drive'
]

class IntegracaoGoogle:
    def __init__(self):
        """Inicializa a integração com Google Sheets."""
        try:
            # Carrega credenciais do arquivo JSON
            credenciais = ServiceAccountCredentials.from_json_keyfile_name(
                'credentials/google_sheets.json',
                SCOPES
            )
            
            # Inicializa cliente
            self.client = gspread.authorize(credenciais)
            
            # Abre planilha
            self.sheet = self.client.open_by_key(
                os.getenv('GOOGLE_SHEETS_ID')
            ).sheet1
            
            logger.info("Integração com Google Sheets inicializada com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao inicializar integração com Google Sheets: {e}")
            raise

    def registrar_interacao(
        self,
        cliente: Dict[str, str],
        acao: str,
        produto: str = "",
        quantidade: str = "",
        feedback: str = ""
    ) -> bool:
        """
        Registra uma interação na planilha do Google Sheets.
        
        Args:
            cliente (Dict): Dicionário com dados do cliente
            acao (str): Tipo de ação realizada
            produto (str): Nome do produto (opcional)
            quantidade (str): Quantidade (opcional)
            feedback (str): Feedback do cliente (opcional)
            
        Returns:
            bool: True se registrou com sucesso
        """
        try:
            # Prepara dados para inserção
            dados = [
                datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                cliente.get('nome', ''),
                cliente.get('numero', ''),
                acao,
                produto,
                quantidade,
                feedback
            ]
            
            # Insere na planilha
            self.sheet.append_row(dados)
            
            logger.info(f"Interação registrada com sucesso: {acao}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao registrar interação no Google Sheets: {e}")
            return False

    def registrar_feedback(
        self,
        cliente: Dict[str, str],
        nota: int,
        comentario: str = ""
    ) -> bool:
        """
        Registra um feedback na planilha.
        
        Args:
            cliente (Dict): Dicionário com dados do cliente
            nota (int): Nota de 0 a 10
            comentario (str): Comentário do cliente
            
        Returns:
            bool: True se registrou com sucesso
        """
        return self.registrar_interacao(
            cliente=cliente,
            acao="deixou_feedback",
            feedback=f"Nota {nota} - {comentario}"
        )

    def registrar_pedido(
        self,
        cliente: Dict[str, str],
        produto: str,
        quantidade: str
    ) -> bool:
        """
        Registra um pedido na planilha.
        
        Args:
            cliente (Dict): Dicionário com dados do cliente
            produto (str): Nome do produto
            quantidade (str): Quantidade pedida
            
        Returns:
            bool: True se registrou com sucesso
        """
        return self.registrar_interacao(
            cliente=cliente,
            acao="realizou_pedido",
            produto=produto,
            quantidade=quantidade
        )

# Instância global
google_sheets = None

def inicializar_google_sheets() -> None:
    """Inicializa a instância global do Google Sheets."""
    global google_sheets
    try:
        google_sheets = IntegracaoGoogle()
    except Exception as e:
        logger.error(f"Erro ao inicializar Google Sheets: {e}")
        google_sheets = None 