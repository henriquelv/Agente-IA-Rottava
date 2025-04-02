import os
import shutil
from datetime import datetime
from loguru import logger

def criar_backup():
    """Cria backup dos bancos de dados."""
    try:
        # Cria diretório de backups se não existir
        backup_dir = 'backups'
        os.makedirs(backup_dir, exist_ok=True)
        
        # Data atual para nome do arquivo
        data = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Lista de bancos para backup
        bancos = [
            'data/pedidos.db',
            'data/feedback.db',
            'data/clientes.db'
        ]
        
        # Faz backup de cada banco
        for banco in bancos:
            if os.path.exists(banco):
                # Nome do arquivo de backup
                nome_backup = f"{os.path.splitext(os.path.basename(banco))[0]}_{data}.db"
                caminho_backup = os.path.join(backup_dir, nome_backup)
                
                # Copia arquivo
                shutil.copy2(banco, caminho_backup)
                logger.info(f"Backup criado: {nome_backup}")
                
        # Remove backups antigos (mantém últimos 7 dias)
        remover_backups_antigos()
        
    except Exception as e:
        logger.error(f"Erro ao criar backup: {e}")
        raise

def remover_backups_antigos():
    """Remove backups mais antigos que 7 dias."""
    try:
        backup_dir = 'backups'
        if not os.path.exists(backup_dir):
            return
            
        # Lista arquivos de backup
        arquivos = os.listdir(backup_dir)
        
        # Data limite (7 dias atrás)
        data_limite = datetime.now().timestamp() - (7 * 24 * 60 * 60)
        
        # Remove arquivos antigos
        for arquivo in arquivos:
            caminho = os.path.join(backup_dir, arquivo)
            if os.path.getmtime(caminho) < data_limite:
                os.remove(caminho)
                logger.info(f"Backup antigo removido: {arquivo}")
                
    except Exception as e:
        logger.error(f"Erro ao remover backups antigos: {e}")
        raise

def verificar_backups():
    """Verifica se os backups estão sendo criados corretamente."""
    try:
        backup_dir = 'backups'
        if not os.path.exists(backup_dir):
            logger.warning("Diretório de backups não encontrado")
            return
            
        # Lista arquivos de backup
        arquivos = os.listdir(backup_dir)
        
        if not arquivos:
            logger.warning("Nenhum backup encontrado")
            return
            
        # Verifica data do último backup
        ultimo_backup = max(arquivos, key=lambda x: os.path.getmtime(os.path.join(backup_dir, x)))
        data_ultimo = datetime.fromtimestamp(os.path.getmtime(os.path.join(backup_dir, ultimo_backup)))
        
        # Verifica se o backup é recente (menos de 24h)
        if (datetime.now() - data_ultimo).days > 1:
            logger.warning("Último backup é muito antigo")
        else:
            logger.info("Backups estão atualizados")
            
    except Exception as e:
        logger.error(f"Erro ao verificar backups: {e}")
        raise

if __name__ == "__main__":
    criar_backup()
    verificar_backups() 