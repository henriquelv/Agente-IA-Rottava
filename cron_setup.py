import os
import subprocess
from datetime import datetime
from loguru import logger

def configurar_cron():
    """Configura as tarefas automáticas no CRON."""
    try:
        # Obtém o caminho absoluto do diretório do projeto
        projeto_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Lista de tarefas para configurar
        tarefas = [
            # Follow-up pós-venda (roda às 10h todos os dias)
            {
                'comando': f'python {os.path.join(projeto_dir, "scripts/followup.py")}',
                'horario': '0 10 * * *'
            },
            # Backup do banco de dados (roda às 3h da manhã)
            {
                'comando': f'python {os.path.join(projeto_dir, "scripts/backup_db.py")}',
                'horario': '0 3 * * *'
            }
        ]
        
        # Obtém as tarefas atuais do CRON
        try:
            resultado = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
            crontab_atual = resultado.stdout
        except:
            crontab_atual = ""
            
        # Prepara novo conteúdo do CRON
        novo_crontab = crontab_atual
        
        # Adiciona cabeçalho com data de atualização
        if "# Tarefas Rottava Agro e Pet" not in novo_crontab:
            novo_crontab += f"\n# Tarefas Rottava Agro e Pet (atualizado em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')})\n"
            
        # Adiciona novas tarefas
        for tarefa in tarefas:
            linha = f"{tarefa['horario']} {tarefa['comando']}"
            if linha not in novo_crontab:
                novo_crontab += f"\n{linha}"
                
        # Salva novo CRON
        processo = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE)
        processo.communicate(input=novo_crontab.encode())
        
        logger.info("Tarefas CRON configuradas com sucesso")
        
    except Exception as e:
        logger.error(f"Erro ao configurar CRON: {e}")
        raise

def verificar_cron():
    """Verifica se as tarefas estão configuradas corretamente."""
    try:
        resultado = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
        crontab = resultado.stdout
        
        # Verifica cada tarefa
        tarefas_ok = True
        for tarefa in ['followup.py', 'backup_db.py']:
            if tarefa not in crontab:
                logger.warning(f"Tarefa {tarefa} não encontrada no CRON")
                tarefas_ok = False
                
        if tarefas_ok:
            logger.info("Todas as tarefas CRON estão configuradas corretamente")
        else:
            logger.warning("Algumas tarefas CRON precisam ser configuradas")
            
    except Exception as e:
        logger.error(f"Erro ao verificar CRON: {e}")
        raise

if __name__ == "__main__":
    configurar_cron()
    verificar_cron() 