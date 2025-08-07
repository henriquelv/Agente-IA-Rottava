from app import app


def test_adicionar_e_listar_produtos(tmp_path):
    arquivo = tmp_path / 'produtos.json'
    app.config['PRODUTOS_ARQUIVO'] = str(arquivo)
    cliente = app.test_client()

    resposta = cliente.post('/api/produtos', json={
        'nome': 'Brinquedo Bola',
        'preco': 9.9,
        'quantidade': 4
    })
    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert dados['status'] == 'success'

    resposta = cliente.get('/api/produtos')
    dados = resposta.get_json()
    assert any(p['nome'] == 'Brinquedo Bola' for p in dados['data'])
