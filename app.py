from flask import Flask, render_template, jsonify, request
from datetime import datetime
import json
import os
from pedidos import GerenciadorPedidos

app = Flask(__name__)
app.config['PRODUTOS_ARQUIVO'] = 'produtos.json'
gerenciador = GerenciadorPedidos()


def _carregar_produtos():
    """Lê a lista de produtos do arquivo configurado."""
    caminho = app.config['PRODUTOS_ARQUIVO']
    if os.path.exists(caminho):
        with open(caminho, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def _salvar_produtos(produtos: list) -> None:
    """Persistir produtos em disco."""
    caminho = app.config['PRODUTOS_ARQUIVO']
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(produtos, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    """Página inicial do painel administrativo."""
    return render_template('index.html')


@app.route('/loja')
def loja():
    """Página pública da loja com os produtos cadastrados."""
    return render_template('loja.html')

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


@app.route('/api/produtos', methods=['GET', 'POST'])
def produtos_api():
    """Lista ou cria produtos do catálogo."""
    try:
        if request.method == 'GET':
            return jsonify({'status': 'success', 'data': _carregar_produtos()})

        dados = request.get_json(force=True)
        produtos = _carregar_produtos()
        novo = {
            'id': (max([p['id'] for p in produtos]) + 1) if produtos else 1,
            'nome': dados.get('nome', '').strip(),
            'preco': float(dados.get('preco', 0)),
            'quantidade': int(dados.get('quantidade', 0)),
            'data_criacao': datetime.now().isoformat(),
            'ultima_atualizacao': datetime.now().isoformat()
        }
        if not novo['nome']:
            return jsonify({'status': 'error', 'message': 'Nome obrigatório'}), 400
        produtos.append(novo)
        _salvar_produtos(produtos)
        return jsonify({'status': 'success', 'data': novo})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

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
