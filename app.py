from flask import Flask, request, redirect, url_for, render_template
import sqlite3

app = Flask(__name__)

BANCO = 'database.db'





# ==========================================
# ROTAS DE CLIENTES (CRUD)
# ==========================================

# 1. LISTAR CLIENTES
@app.route('/clientes')
def listar_clientes():
    conn = sqlite3.connect(BANCO)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, nome, email, telefone, endereco, total_compras FROM Cliente")
    clientes = cursor.fetchall()
    
    conn.close()
    return render_template('clientes.html', clientes=clientes)


# 2. CADASTRAR CLIENTE
@app.route('/cadastrar-cliente', methods=['POST'])
def cadastrar_cliente():
    nome = request.form.get('nome')
    email = request.form.get('email')
    telefone = request.form.get('telefone')
    endereco = request.form.get('endereco')
    total_compras = 0.0 

    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Cliente (nome, email, telefone, endereco, total_compras)
        VALUES (?, ?, ?, ?, ?)
    """, (nome, email, telefone, endereco, total_compras))

    conn.commit()
    conn.close()

    # Ajustado para usar url_for apontando para a função listar_clientes
    return redirect(url_for('listar_clientes'))


# 3. EDITAR CLIENTE (Salvar alterações)
@app.route('/editar-cliente/<int:id>', methods=['POST'])
def editar_cliente(id):
    nome = request.form.get('nome')
    email = request.form.get('email')
    telefone = request.form.get('telefone')
    endereco = request.form.get('endereco')
    total_compras = request.form.get('total_compras')

    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE Cliente 
        SET nome = ?, email = ?, telefone = ?, endereco = ?, total_compras = ?
        WHERE id = ?
    """, (nome, email, telefone, endereco, total_compras, id))

    conn.commit()
    conn.close()

    # Ajustado para usar url_for apontando para a função listar_clientes
    return redirect(url_for('listar_clientes'))


# 4. EXCLUIR CLIENTE
@app.route('/excluir-cliente/<int:id>', methods=['POST', 'GET'])
def excluir_cliente(id):
    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM Cliente WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    # Ajustado para usar url_for apontando para a função listar_clientes
    return redirect(url_for('listar_clientes'))


# ==========================================
# ROTAS DE PRODUTOS (CRUD)
# ==========================================

# 1. LISTAR PRODUTOS
@app.route('/produtos')
def listar_produtos():
    conn = sqlite3.connect(BANCO)
    # Permite acessar as colunas pelo nome (ex: produto['nome']) no HTML
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Busca os produtos com as colunas exatas da imagem do seu banco
    cursor.execute("SELECT id, nome, marca, preco, quantidade_estoque, descricao FROM Produtos")
    produtos = cursor.fetchall()
    
    conn.close()
    return render_template('produtos.html', produtos=produtos)


# 2. CADASTRAR PRODUTO
@app.route('/cadastrar-produto', methods=['POST','get'])
def cadastrar_produto():
    nome = request.form.get('nome')
    marca = request.form.get('marca')
    preco = request.form.get('preco')
    quantidade_estoque = request.form.get('quantidade_estoque')
    descricao = request.form.get('descricao')

    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    # Query ajustada para bater com as colunas da tabela 'Produtos' do seu print
    cursor.execute("""
        INSERT INTO Produtos (nome, marca, preco, quantidade_estoque, descricao)
        VALUES (?, ?, ?, ?, ?)
    """, (nome, marca, preco, quantidade_estoque, descricao))

    conn.commit()
    conn.close()

    # Redireciona utilizando url_for para a função de listagem
    return redirect(url_for('listar_produtos'))


# 3. EDITAR PRODUTO (Salvar alterações)
@app.route('/editar-produto/<int:id>', methods=['POST'])
def editar_produto(id):
    nome = request.form.get('nome')
    marca = request.form.get('marca')
    preco = request.form.get('preco')
    quantidade_estoque = request.form.get('quantidade_estoque')
    descricao = request.form.get('descricao')

    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE Produtos 
        SET nome = ?, marca = ?, preco = ?, quantidade_estoque = ?, descricao = ?
        WHERE id = ?
    """, (nome, marca, preco, quantidade_estoque, descricao, id))

    conn.commit()
    conn.close()

    return redirect(url_for('listar_produtos'))


# 4. EXCLUIR PRODUTO
@app.route('/excluir-produto/<int:id>', methods=['POST', 'GET'])
def excluir_produto(id):
    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM Produtos WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect(url_for('listar_produtos'))



# ==========================================
# ROTAS DE VENDAS (CRUD)
# ==========================================

# 1. LISTAR VENDAS
@app.route('/vendas')
def listar_vendas():
    conn = sqlite3.connect(BANCO)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Busca todas as vendas trazendo os nomes amigáveis do Cliente e do Produto associados
    cursor.execute('''
        SELECT 
            Vendas.id,
            Cliente.nome AS cliente_nome,
            Produtos.nome AS produto_nome,
            Vendas.quantidade,
            Vendas.data_venda,
            Vendas.valor_total,
            Vendas.id_cliente,
            Vendas.id_produto
        FROM Vendas
        JOIN Cliente ON Vendas.id_cliente = cliente.id
        JOIN Produtos ON Vendas.id_produto = Produtos.id
        ORDER BY Vendas.id DESC
    ''')
    vendas = cursor.fetchall()
    
    # Busca listas de clientes e produtos para alimentar os Dropdowns (selects) do formulário
    cursor.execute("SELECT id, nome FROM Cliente ORDER BY nome ASC")
    clientes = cursor.fetchall()
    
    cursor.execute("SELECT id, nome, preco FROM Produtos WHERE quantidade_estoque > 0 ORDER BY nome ASC")
    produtos = cursor.fetchall()
    
    conn.close()
    return render_template('vendas.html', vendas=vendas, clientes=clientes, produtos=produtos)


# 2. CADASTRAR VENDA
@app.route('/cadastrar-venda', methods=['POST'])
def cadastrar_venda():
    cliente_id = request.form.get('cliente_id')
    produto_id = request.form.get('produto_id')
    quantidade = int(request.form.get('quantidade'))
    data_venda = request.form.get('data_venda')

    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    # 1. Descobrir o preço do produto para calcular o valor total
    cursor.execute("SELECT preco, quantidade_estoque FROM Produtos WHERE id = ?", (produto_id,))
    produto = cursor.fetchone()
    
    if produto:
        preco_unitario = produto[0]
        estoque_atual = produto[1]
        
        # Opcional: Validar se há estoque suficiente antes de vender
        if quantidade <= estoque_atual:
            valor_total = preco_unitario * quantidade

            # 2. Inserir o registro na tabela Vendas
            cursor.execute("""
                INSERT INTO Vendas (id_cliente, id_produto, quantidade, valor_total, data_venda)
                VALUES (?, ?, ?, ?, ?)
            """, (cliente_id, produto_id, quantidade, valor_total, data_venda))

            # 3. Atualizar o estoque do Produto (Subtrair a quantidade vendida)
            cursor.execute("""
                UPDATE Produtos 
                SET quantidade_estoque = quantidade_estoque - ? 
                WHERE id = ?
            """, (quantidade, produto_id))

            # 4. Atualizar o histórico do Cliente (Somar o valor total ao total_compras)
            cursor.execute("""
                UPDATE Cliente 
                SET total_compras = total_compras + ? 
                WHERE id = ?
            """, (valor_total, cliente_id))

            conn.commit()

    conn.close()
    return redirect(url_for('listar_vendas'))


# 3. EDITAR VENDA (Salvar alterações)
@app.route('/editar-venda/<int:id>', methods=['POST'])
def editar_venda(id):
    cliente_id = request.form.get('cliente_id')
    produto_id = request.form.get('produto_id')
    quantidade_nova = int(request.form.get('quantidade'))
    data_venda = request.form.get('data_venda')

    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    # --- ESTORNO DOS VALORES ANTIGOS ---
    # Pegamos os dados originais da venda para devolver o estoque e abater do cliente antes de recalcular
    cursor.execute("SELECT cliente_id, produto_id, quantidade, valor_total FROM Vendas WHERE id = ?", (id,))
    venda_antiga = cursor.fetchone()
    
    if venda_antiga:
        cli_antigo_id, prod_antigo_id, quantidade_antiga, val_antigo = venda_antiga
        
        # Devolve a quantidade antiga ao produto antigo
        cursor.execute("UPDATE Produtos SET quantidade = quantidade + ? WHERE id = ?", (quantidade_antiga, prod_antigo_id))
        # Abate o valor antigo do cliente antigo
        cursor.execute("UPDATE Cliente SET total_compras = total_compras - ? WHERE id = ?", (val_antigo, cli_antigo_id))

    # --- RECALCULANDO COM OS NOVOS DADOS ---
    cursor.execute("SELECT preco FROM Produtos WHERE id = ?", (produto_id,))
    preco_unitario = cursor.fetchone()[0]
    valor_total_novo = preco_unitario * quantidade_nova

    # Atualiza a tabela Vendas
    cursor.execute("""
        UPDATE Vendas 
        SET id_cliente = ?, id_produto = ?, quantidade = ?, valor_total = ?, data_venda = ?
        WHERE id = ?
    """, (cliente_id, produto_id, quantidade_nova, valor_total_novo, data_venda, id))

    # Deduz o estoque do novo produto escolhido
    cursor.execute("UPDATE Produtos SET quantidade = quantidade - ? WHERE id = ?", (quantidade_nova, produto_id))
    # Acrescenta o valor novo ao novo cliente escolhido
    cursor.execute("UPDATE Cliente SET total_compras = total_compras + ? WHERE id = ?", (valor_total_novo, cliente_id))

    conn.commit()
    conn.close()

    return redirect(url_for('listar_vendas'))


# 4. EXCLUIR VENDA (Com devolução de estoque e saldo)
@app.route('/excluir-venda/<int:id>', methods=['POST', 'GET'])
def excluir_venda(id):
    conn = sqlite3.connect(BANCO)
    cursor = conn.cursor()

    # Antes de apagar, busca os dados da venda para estornar as quantidades e valores
    cursor.execute("SELECT id_cliente, id_produto, quantidade, valor_total FROM Vendas WHERE id = ?", (id,))
    venda = cursor.fetchone()

    if venda:
        cliente_id, produto_id, quantidade, valor_total = venda

        # Devolve os produtos para o estoque
        cursor.execute("UPDATE Produtos SET quantidade_estoque = quantidade_estoque + ? WHERE id = ?", (quantidade, produto_id))

        # Remove o valor gasto do histórico do cliente
        cursor.execute("UPDATE Cliente SET total_compras = total_compras - ? WHERE id = ?", (valor_total, cliente_id))

        # Exclui definitivamente a venda
        cursor.execute("DELETE FROM Vendas WHERE id = ?", (id,))
        conn.commit()

    conn.close()
    return redirect(url_for('listar_vendas'))

# ==========================================
# PAINEL PRINCIPAL
# ==========================================

@app.route('/')
def dashboard():
    return render_template('dashboard.html')


if __name__ == '__main__':
    app.run(debug=True)