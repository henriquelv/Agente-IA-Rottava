import os
from typing import Optional, Dict, List
from datetime import datetime

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - fallback when package missing
    def load_dotenv(*args, **kwargs):
        return False

try:
    from loguru import logger
except Exception:  # pragma: no cover - fallback logger
    import logging
    logger = logging.getLogger(__name__)

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - OpenAI optional
    OpenAI = None

# Carrega variáveis de ambiente e inicializa cliente OpenAI quando disponível
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY")) if OpenAI else None


def detectar_intencao_compra(mensagem: str) -> bool:
    """Detecta se a mensagem indica intenção de compra."""
    palavras_chave = [
        "quero comprar",
        "quero esse",
        "quero esse produto",
        "gostei desse produto",
        "pode reservar",
        "reserva pra mim",
        "vou levar",
        "quanto custa",
        "preço",
        "valor",
    ]
    mensagem = mensagem.lower()
    return any(palavra in mensagem for palavra in palavras_chave)


def extrair_quantidade(mensagem: str) -> str:
    """Extrai quantidade mencionada na mensagem."""
    import re

    padroes = [
        r"(\d+(?:\.\d+)?)\s*(kg|kilos?|g|gramas?)",
        r"(\d+(?:\.\d+)?)\s*(unidades?|unid)",
        r"(\d+(?:\.\d+)?)\s*(pacotes?|pct)",
        r"(\d+(?:\.\d+)?)\s*(l|litros?)",
    ]
    mensagem = mensagem.lower()
    for padrao in padroes:
        match = re.search(padrao, mensagem)
        if match:
            quantidade = match.group(1)
            unidade = match.group(2).lower()
            mapa_unidades = {
                'kilos': 'kg',
                'kilo': 'kg',
                'kg': 'kg',
                'gramas': 'g',
                'g': 'g',
                'unidades': 'unidades',
                'unid': 'unidades',
                'pacotes': 'pacotes',
                'pct': 'pacotes',
                'l': 'l',
                'litros': 'l',
            }
            unidade_normalizada = mapa_unidades.get(unidade, unidade)
            return f"{quantidade} {unidade_normalizada}"
    return "1 unidade"


def formatar_sugestoes(similares: list) -> str:
    """Formata a lista de produtos similares em uma mensagem."""
    if not similares:
        return ""
    mensagem = "\n\nMas temos algumas opções semelhantes que talvez você goste:\n\n"
    for produto in similares:
        mensagem += f"{produto['nome']} – R${produto['preco']:.2f}\n"
    return mensagem


def responder_mensagem(mensagem_usuario: str, numero_cliente: str) -> str:
    """Responde à mensagem do usuário usando IA."""
    try:
        from clientes import registrar_cliente, get_saudacao_personalizada
        from feedback_service import (
            solicitar_feedback,
            verificar_feedback_pendente,
            processar_resposta_feedback,
        )
        from ia_pet import analisar_perfil_pet
        from integracoes_google import google_sheets
    except Exception as e:  # pragma: no cover - dependências opcionais
        logger.error(f"Erro ao importar dependências: {e}")
        return "Desculpe, tive um problema ao processar sua mensagem. Pode tentar novamente?"

    try:
        registrar_cliente(numero_cliente)

        if verificar_feedback_pendente(numero_cliente):
            if processar_resposta_feedback(numero_cliente, mensagem_usuario):
                return "Obrigado pelo seu feedback! 😊"

        resposta_pet = analisar_perfil_pet(mensagem_usuario, numero_cliente)
        if resposta_pet:
            return resposta_pet

        if detectar_intencao_compra(mensagem_usuario):
            quantidade = extrair_quantidade(mensagem_usuario)
            if google_sheets:
                google_sheets.registrar_interacao(
                    cliente={"numero": numero_cliente},
                    acao="intencao_compra",
                    quantidade=quantidade,
                )

        if not client:
            return "Desculpe, não consigo responder agora."

        prompt = f"""
Você é o assistente virtual da Rottava Agro e Pet, uma loja especializada em produtos para pets.
Seu nome é Rottava e você deve ser amigável e profissional.

Cliente: {mensagem_usuario}

{get_saudacao_personalizada(numero_cliente)}

Responda de forma natural e amigável, mantendo o tom profissional.
Se não souber algo, seja honesto e sugira falar com um atendente.
"""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}],
            temperature=0.7,
            max_tokens=150,
        )
        resposta = response.choices[0].message.content

        if google_sheets:
            google_sheets.registrar_interacao(
                cliente={"numero": numero_cliente},
                acao="consulta",
                feedback=resposta,
            )

        if "obrigado" in mensagem_usuario.lower() or "valeu" in mensagem_usuario.lower():
            if not verificar_feedback_pendente(numero_cliente):
                solicitar_feedback(numero_cliente)

        return resposta
    except Exception as e:  # pragma: no cover - erro geral
        logger.error(f"Erro ao processar mensagem: {e}")
        return "Desculpe, tive um problema ao processar sua mensagem. Pode tentar novamente?"
