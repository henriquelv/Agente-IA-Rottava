import yaml
import openai
import os
from dotenv import load_dotenv
from estoque.estoque_service import buscar_produto_por_nome, buscar_similares, listar_produtos
from whatsapp_bot.service import notificar_responsavel
from mascote.personality_config import get_mascote
from common.clientes import registrar_cliente, get_saudacao_personalizada
from common.pedidos import registrar_rascunho, get_mensagem_confirmacao
from common.logger import registrar_fallback, registrar_interacao
from common.ia_pet import analisar_perfil_pet, montar_resposta_pet
from feedback.feedback_service import solicitar_feedback, verificar_feedback_pendente
from common.integracoes_google import google_sheets
from typing import Optional, Dict, List
from datetime import datetime
from loguru import logger
from openai import OpenAI

# Carrega variáveis de ambiente
load_dotenv()

# Inicializa cliente OpenAI
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

def detectar_intencao_compra(mensagem: str) -> bool:
    """
    Detecta se a mensagem indica intenção de compra.
    
    Args:
        mensagem (str): Mensagem do usuário
        
    Returns:
        bool: True se detectou intenção de compra
    """
    palavras_chave = [
        "quero comprar",
        "quero esse",
        "quero esse produto",
        "pode reservar",
        "reserva pra mim",
        "vou levar",
        "quanto custa",
        "preço",
        "valor"
    ]
    
    mensagem = mensagem.lower()
    return any(palavra in mensagem for palavra in palavras_chave)

def extrair_quantidade(mensagem: str) -> str:
    """
    Extrai quantidade mencionada na mensagem.
    
    Args:
        mensagem (str): Mensagem do usuário
        
    Returns:
        str: Quantidade extraída ou string vazia
    """
    import re
    
    # Padrões de quantidade
    padroes = [
        r'(\d+)\s*(kg|kilos?|g|gramas?)',
        r'(\d+)\s*(unidades?|unid)',
        r'(\d+)\s*(pacotes?|pct)'
    ]
    
    mensagem = mensagem.lower()
    
    for padrao in padroes:
        match = re.search(padrao, mensagem)
        if match:
            return f"{match.group(1)} {match.group(2)}"
            
    return ""

def formatar_sugestoes(similares: list) -> str:
    """
    Formata a lista de produtos similares em uma mensagem.
    
    Args:
        similares (list): Lista de produtos similares
        
    Returns:
        str: Mensagem formatada com as sugestões
    """
    if not similares:
        return ""
        
    mensagem = "\n\nMas temos algumas opções semelhantes que talvez você goste:\n\n"
    
    for produto in similares:
        mensagem += f"{produto['nome']} – R${produto['preco']:.2f}\n"
        
    return mensagem

def responder_mensagem(mensagem_usuario: str, numero_cliente: str) -> str:
    """
    Responde à mensagem do usuário usando IA.
    
    Args:
        mensagem_usuario (str): Mensagem recebida
        numero_cliente (str): Número do cliente
        
    Returns:
        str: Resposta gerada
    """
    try:
        # Registra/atualiza cliente
        registrar_cliente(numero_cliente)
        
        # Verifica se é uma resposta de feedback
        if verificar_feedback_pendente(numero_cliente):
            from feedback.feedback_service import processar_resposta_feedback
            if processar_resposta_feedback(numero_cliente, mensagem_usuario):
                return "Obrigado pelo seu feedback! 😊"
        
        # Analisa perfil do pet se mencionado
        resposta_pet = analisar_perfil_pet(mensagem_usuario, numero_cliente)
        if resposta_pet:
            return resposta_pet
            
        # Detecta intenção de compra
        if detectar_intencao_compra(mensagem_usuario):
            quantidade = extrair_quantidade(mensagem_usuario)
            
            # Registra interação no Google Sheets
            if google_sheets:
                google_sheets.registrar_interacao(
                    cliente={'numero': numero_cliente},
                    acao="intencao_compra",
                    quantidade=quantidade
                )
        
        # Monta prompt para IA
        prompt = f"""
        Você é o assistente virtual da Rottava Agro e Pet, uma loja especializada em produtos para pets.
        Seu nome é Rottava e você deve ser amigável e profissional.
        
        Cliente: {mensagem_usuario}
        
        {get_saudacao_personalizada(numero_cliente)}
        
        Responda de forma natural e amigável, mantendo o tom profissional.
        Se não souber algo, seja honesto e sugira falar com um atendente.
        """
        
        # Gera resposta com OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=150
        )
        
        resposta = response.choices[0].message.content
        
        # Registra interação no Google Sheets
        if google_sheets:
            google_sheets.registrar_interacao(
                cliente={'numero': numero_cliente},
                acao="consulta",
                feedback=resposta
            )
        
        # Verifica se deve solicitar feedback
        if "obrigado" in mensagem_usuario.lower() or "valeu" in mensagem_usuario.lower():
            if not verificar_feedback_pendente(numero_cliente):
                solicitar_feedback(numero_cliente)
        
        return resposta
        
    except Exception as e:
        logger.error(f"Erro ao processar mensagem: {e}")
        return "Desculpe, tive um problema ao processar sua mensagem. Pode tentar novamente?"
