import re
from typing import Dict, List, Optional
from loguru import logger
from estoque.estoque_service import buscar_similares
from whatsapp_bot.service import enviar_mensagem

def extrair_termos_pet(mensagem: str) -> Dict[str, str]:
    """
    Extrai termos relacionados ao pet da mensagem.
    
    Args:
        mensagem (str): Mensagem do cliente
        
    Returns:
        Dict[str, str]: Dicionário com termos extraídos
    """
    termos = {
        'especie': '',
        'idade': '',
        'porte': '',
        'raca': '',
        'condicao': ''
    }
    
    # Padrões de regex para extração
    padroes = {
        'especie': r'(cachorro|gato|ave|peixe|hamster|coelho)',
        'idade': r'(\d+)\s*(anos?|meses?|dias?)',
        'porte': r'(pequeno|medio|grande)',
        'raca': r'raca\s+([a-zA-Z\s]+)',
        'condicao': r'(castrado|esterilizado|gestante|idoso|filhote)'
    }
    
    # Extrai termos
    for chave, padrao in padroes.items():
        match = re.search(padrao, mensagem.lower())
        if match:
            termos[chave] = match.group(1)
            
    return termos

def validar_perfil_pet(perfil: Dict[str, str]) -> bool:
    """
    Valida se o perfil do pet está completo.
    
    Args:
        perfil (Dict): Dicionário com perfil do pet
        
    Returns:
        bool: True se perfil está completo
    """
    # Mínimo necessário: espécie e idade ou porte
    return bool(perfil['especie'] and (perfil['idade'] or perfil['porte']))

def montar_resposta_pet(
    perfil: Dict[str, str],
    numero_cliente: str,
    incluir_botoes: bool = True
) -> str:
    """
    Monta resposta personalizada baseada no perfil do pet.
    
    Args:
        perfil (Dict): Perfil do pet
        numero_cliente (str): Número do cliente
        incluir_botoes (bool): Se deve incluir botões interativos
        
    Returns:
        str: Mensagem de resposta
    """
    try:
        # Monta descrição do pet
        descricao = []
        if perfil['especie']:
            descricao.append(f"um {perfil['especie']}")
        if perfil['idade']:
            descricao.append(f"de {perfil['idade']}")
        if perfil['porte']:
            descricao.append(f"porte {perfil['porte']}")
        if perfil['raca']:
            descricao.append(f"da raça {perfil['raca']}")
            
        descricao_pet = " ".join(descricao)
        
        # Busca produtos similares
        produtos = buscar_similares(
            nome="",  # Busca por categoria
            categoria=perfil['especie'],
            preco=0.0  # Sem filtro de preço
        )
        
        if not produtos:
            return (
                f"Entendi que você tem {descricao_pet}! 🐾\n\n"
                "Infelizmente não encontrei produtos específicos para seu pet no momento. "
                "Você pode me dizer qual tipo de produto está procurando?"
            )
            
        # Monta mensagem base
        mensagem = (
            f"Entendi que você tem {descricao_pet}! 🐾\n\n"
            "Encontrei alguns produtos que podem ser interessantes:\n\n"
        )
        
        # Adiciona produtos
        for i, produto in enumerate(produtos[:3], 1):
            mensagem += f"{i}. {produto['nome']} - R$ {produto['preco']:.2f}\n"
            
        # Adiciona instruções
        mensagem += "\nPara saber mais sobre algum produto, digite o número dele."
        
        # Envia mensagem com botões se solicitado
        if incluir_botoes:
            botoes = []
            for produto in produtos[:3]:
                botoes.append({
                    'id': str(produto['id']),
                    'texto': f"Ver {produto['nome']}"
                })
                
            enviar_mensagem(numero_cliente, mensagem, botoes=botoes)
            return ""  # Retorna vazio pois já enviou
            
        return mensagem
        
    except Exception as e:
        logger.error(f"Erro ao montar resposta para pet: {e}")
        return (
            "Desculpe, tive um problema ao processar as informações do seu pet. "
            "Você pode me contar mais sobre ele?"
        )

def analisar_perfil_pet(mensagem: str, numero_cliente: str) -> Optional[str]:
    """
    Analisa a mensagem em busca de informações sobre o pet.
    
    Args:
        mensagem (str): Mensagem do cliente
        numero_cliente (str): Número do cliente
        
    Returns:
        Optional[str]: Resposta se encontrou perfil, None caso contrário
    """
    try:
        # Extrai termos
        termos = extrair_termos_pet(mensagem)
        
        # Verifica se encontrou informações relevantes
        if not termos['especie']:
            return None
            
        # Valida perfil
        if not validar_perfil_pet(termos):
            return (
                "Entendi que você tem um pet! 🐾\n\n"
                "Para te ajudar melhor, me diga:\n"
                "1. Qual a espécie (cachorro, gato, etc)?\n"
                "2. Qual a idade ou porte?"
            )
            
        # Monta e retorna resposta
        return montar_resposta_pet(termos, numero_cliente)
        
    except Exception as e:
        logger.error(f"Erro ao analisar perfil do pet: {e}")
        return None 