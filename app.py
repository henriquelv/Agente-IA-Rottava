from flask import Flask, render_template, jsonify, request
from datetime import datetime
import os
from common.pedidos import GerenciadorPedidos

app = Flask(__name__)
gerenciador = GerenciadorPedidos()

@app.route('/')
def index():
    """Página inicial do painel administrativo."""
    return render_template('index.html')

@app.route('/api/pedidos')
def listar_pedidos():
    """Lista todos os rascunhos de pedidos."""
    try:
        pedidos = gerenciador.pedidos
        
        # Ordena por data de criação (mais recentes primeiro)
        pedidos.sort(key=lambda x: x['data_criacao'], reverse=True)
        
        # Formata as datas
        for pedido in pedidos:
            pedido['data_criacao'] = datetime.fromisoformat(pedido['data_criacao']).strftime('%d/%m/%Y %H:%M')
            pedido['ultima_atualizacao'] = datetime.fromisoformat(pedido['ultima_atualizacao']).strftime('%d/%m/%Y %H:%M')
            
        return jsonify({
            'status': 'success',
            'data': pedidos
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/pedidos/<int:pedido_id>', methods=['PUT'])
def atualizar_status(pedido_id):
    """Atualiza o status de um pedido."""
    try:
        novo_status = request.json.get('status')
        if not novo_status:
            return jsonify({
                'status': 'error',
                'message': 'Status não fornecido'
            }), 400
            
        # Encontra o pedido
        pedido = next((p for p in gerenciador.pedidos if p['id'] == pedido_id), None)
        if not pedido:
            return jsonify({
                'status': 'error',
                'message': 'Pedido não encontrado'
            }), 404
            
        # Atualiza o status
        pedido['status'] = novo_status
        pedido['ultima_atualizacao'] = datetime.now().isoformat()
        
        # Salva as alterações
        if gerenciador._salvar_pedidos():
            return jsonify({
                'status': 'success',
                'data': pedido
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Erro ao salvar alterações'
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True) 