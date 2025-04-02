import json
import os
from typing import Dict, Any
from loguru import logger

def get_mascote() -> Dict[str, Any]:
    """
    Carrega e retorna as configurações do mascote do arquivo JSON.
    
    Returns:
        Dict[str, Any]: Dicionário com as configurações do mascote
    """
    try:
        # Tenta carregar do arquivo JSON
        with open('mascote/personality_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
            logger.info("Configuração do mascote carregada com sucesso")
            return config
            
    except FileNotFoundError:
        logger.warning("Arquivo personality_config.json não encontrado, usando configuração padrão")
        return get_configuracao_padrao()
    except json.JSONDecodeError as e:
        logger.error(f"Erro ao decodificar arquivo JSON: {e}")
        return get_configuracao_padrao()
    except Exception as e:
        logger.error(f"Erro ao carregar configuração do mascote: {e}")
        return get_configuracao_padrao()

def get_configuracao_padrao() -> Dict[str, Any]:
    """
    Retorna a configuração padrão do mascote caso o arquivo não seja encontrado.
    
    Returns:
        Dict[str, Any]: Configuração padrão do mascote
    """
    return {
        "name": "Rottava",
        "emoji": "🐾",
        "greetings": [
            "Olá! Como posso ajudar você hoje? 🐾",
            "Oi! Que bom ver você por aqui! Como posso ajudar? 🐾",
            "Olá! Estou aqui para ajudar com suas dúvidas! 🐾"
        ],
        "farewells": [
            "Até mais! Se precisar de algo, estou aqui! 🐾",
            "Tchau! Volte sempre! 🐾",
            "Até a próxima! Foi um prazer ajudar! 🐾"
        ],
        "error_messages": [
            "Ops! Parece que tive um probleminha aqui. Pode tentar novamente? 🐾",
            "Desculpe, não consegui processar isso. Pode reformular? 🐾",
            "Hmm, não entendi bem. Pode explicar de outra forma? 🐾"
        ],
        "product_query": [
            "Vou verificar isso para você! 🐾",
            "Deixa eu dar uma olhada no estoque! 🐾",
            "Vou procurar essa informação! 🐾"
        ],
        "out_of_stock": [
            "Infelizmente este produto está fora de estoque no momento. Deseja ser avisado quando chegar? 🐾",
            "Este produto está temporariamente indisponível. Posso te avisar quando chegar! 🐾"
        ],
        "price_query": [
            "Vou verificar o preço para você! 🐾",
            "Deixa eu dar uma olhada no preço! 🐾"
        ],
        "location": [
            "Estamos localizados na Rua das Flores, 123 - Centro 🏪",
            "Nossa loja fica na Rua das Flores, 123 - Centro. Venha nos visitar! 🏪"
        ],
        "hours": [
            "Funcionamos de segunda a sábado, das 8h às 18h! 🕒",
            "Estamos abertos de segunda a sábado, das 8h às 18h! ��"
        ]
    } 