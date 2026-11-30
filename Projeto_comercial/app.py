
import os
from decimal import Decimal

from dotenv import load_dotenv
from flask import Flask, abort, render_template, request
from mysql.connector import Error

from conexao import consultar, consultar_um

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv(
    "FLASK_SECRET_KEY",
    "chave-local-apenas-para-desenvolvimento"
)


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


@app.route("/produtos")
def produtos():
    busca = request.args.get("busca", "").strip()

    sql = """
        SELECT
            p.id_produto AS id,
            p.nome_produto AS produto,
            c.categoria AS categoria,
            p.preco_unit AS preco
        FROM produtos AS p
        INNER JOIN categorias AS c
            ON c.id_categoria = p.id_categoria
        WHERE p.nome_produto LIKE %s
        ORDER BY p.nome_produto
    """

    dados = consultar(sql, (f"%{busca}%",))

    return render_template(
        "tabela.html",
        titulo="Produtos",
        dados=dados,
        busca=busca,
        vazio="Nenhum produto encontrado."
    )


@app.route("/clientes")
def clientes():
    busca = request.args.get("busca", "").strip()

    sql = """
        SELECT
            id_cliente AS id,
            nome,
            sobrenome,
            email
        FROM clientes
        WHERE CONCAT(nome, ' ', sobrenome) LIKE %s
        ORDER BY nome, sobrenome
    """

    dados = consultar(sql, (f"%{busca}%",))

    return render_template(
        "tabela.html",
        titulo="Clientes",
        dados=dados,
        busca=busca,
        vazio="Nenhum cliente encontrado."
    )


@app.route("/lojas")
def lojas():
    sql = """
        SELECT
            l.id_loja AS id,
            l.loja,
            loc.cidade,
            loc.estado
        FROM lojas AS l
        INNER JOIN locais AS loc
            ON loc.id_local = l.id_local
        ORDER BY l.loja
    """

    dados = consultar(sql)

    return render_template(
        "tabela.html",
        titulo="Lojas",
        dados=dados,
        vazio="Nenhuma loja cadastrada."
    )


@app.route("/relatorios")
def relatorios():
    sql = """
        SELECT
            'Total de produtos' AS indicador,
            COUNT(*) AS quantidade
        FROM produtos

        UNION ALL

        SELECT 'Total de clientes', COUNT(*)
        FROM clientes

        UNION ALL

        SELECT 'Total de lojas', COUNT(*)
        FROM lojas

        UNION ALL

        SELECT 'Total de vendedores', COUNT(*)
        FROM vendedores

        UNION ALL

        SELECT 'Total de pedidos', COUNT(*)
        FROM pedidos

        UNION ALL

        SELECT
            'Faturamento total (R$)',
            COALESCE(SUM(valor_total), 0)
        FROM pedidos
    """

    dados = consultar(sql)

    return render_template(
        "tabela.html",
        titulo="Relatórios",
        dados=dados,
        vazio="Não existem dados para os relatórios."
    )


@app.route("/pedidos")
def pedidos():
    sql = """
        SELECT
            p.id_pedido AS id,
            p.data_pedido AS data,
            CONCAT(c.nome, ' ', c.sobrenome) AS cliente,
            l.loja,
            v.nome AS vendedor,
            s.descricao AS status,
            p.valor_total AS total,
            p.origem_registro AS origem
        FROM pedidos AS p
        INNER JOIN clientes AS c
            ON c.id_cliente = p.id_cliente
        INNER JOIN lojas AS l
            ON l.id_loja = p.id_loja
        INNER JOIN status_pedido AS s
            ON s.id_status = p.id_status
        LEFT JOIN vendedores AS v
            ON v.id_vendedor = p.id_vendedor
        ORDER BY p.id_pedido DESC
        LIMIT 100
    """

    dados = consultar(sql)

    return render_template(
        "tabela.html",
        titulo="Pedidos (100 mais recentes)",
        dados=dados,
        detalhe="pedido_detalhe",
        vazio="Nenhum pedido encontrado."
    )


@app.route("/categorias")
def categorias():
    sql = """
        SELECT
            id_categoria AS id,
            categoria
        FROM categorias
        ORDER BY categoria
    """

    dados = consultar(sql)

    return render_template(
        "tabela.html",
        titulo="Categorias",
        dados=dados,
        vazio="Nenhuma categoria cadastrada."
    )


@app.route("/vendedores")
def vendedores():
    sql = """
        SELECT
            v.id_vendedor AS id,
            v.nome,
            v.email,
            l.loja
        FROM vendedores AS v
        INNER JOIN lojas AS l
            ON l.id_loja = v.id_loja
        ORDER BY v.nome
    """

    dados = consultar(sql)

    return render_template(
        "tabela.html",
        titulo="Vendedores",
        dados=dados,
        vazio="Nenhum vendedor cadastrado."
    )


@app.route("/locais")
def locais():
    sql = """
        SELECT
            id_local AS id,
            cidade,
            estado
        FROM locais
        ORDER BY cidade
    """

    dados = consultar(sql)

    return render_template(
        "tabela.html",
        titulo="Locais",
        dados=dados,
        vazio="Nenhum local cadastrado."
    )


@app.route("/pedidos/<int:ident>")
def pedido_detalhe(ident):

    pedido = consultar_um(
        """
        SELECT
            p.id_pedido AS ID_Pedido,
            p.data_pedido AS Data_Pedido,
            p.valor_total AS Valor_Total,
            p.origem_registro AS Origem_Registro,
            CONCAT(c.nome, ' ', c.sobrenome) AS Cliente,
            l.loja AS Loja,
            v.nome AS Vendedor,
            s.descricao AS Status
        FROM pedidos AS p
        INNER JOIN clientes AS c
            ON c.id_cliente = p.id_cliente
        INNER JOIN lojas AS l
            ON l.id_loja = p.id_loja
        INNER JOIN status_pedido AS s
            ON s.id_status = p.id_status
        LEFT JOIN vendedores AS v
            ON v.id_vendedor = p.id_vendedor
        WHERE p.id_pedido = %s
        """,
        (ident,)
    )

    if pedido is None:
        abort(404)

    itens = consultar(
        """
        SELECT
            pr.nome_produto AS Produto,
            i.quantidade AS Quantidade,
            i.preco_unit AS Preco,
            i.desconto_valor AS Desconto,
            (
                i.quantidade * i.preco_unit
                - COALESCE(i.desconto_valor, 0)
                + COALESCE(i.ajuste_valor, 0)
            ) AS Subtotal
        FROM itens_pedido AS i
        INNER JOIN produtos AS pr
            ON pr.id_produto = i.id_produto
        WHERE i.id_pedido = %s
        ORDER BY i.id_item
        """,
        (ident,)
    )

    pagamentos = consultar(
        """
        SELECT
            pg.id_pagamento AS ID,
            f.descricao AS Forma,
            s.descricao AS Status,
            pg.valor_pagamento AS Valor,
            pg.data_pagamento AS Data
        FROM pagamentos AS pg
        INNER JOIN formas_pagamento AS f
            ON f.id_forma = pg.id_forma
        INNER JOIN status_pagamento AS s
            ON s.id_status = pg.id_status
        WHERE pg.id_pedido = %s
        ORDER BY pg.id_pagamento
        """,
        (ident,)
    )

    soma_itens = sum(
        (
            Decimal(str(item["Subtotal"] or 0))
            for item in itens
        ),
        Decimal("0.00")
    )

    return render_template(
        "pedido_detalhe.html",
        pedido=pedido,
        itens=itens,
        pagamentos=pagamentos,
        soma_itens=soma_itens
    )


@app.errorhandler(404)
def pagina_nao_encontrada(error):
    return render_template(
        "erro.html",
        mensagem="Página não encontrada."
    ), 404


@app.errorhandler(Error)
def erro_banco(error):
    app.logger.exception("Falha na conexão ou consulta MySQL.")

    return render_template(
        "erro.html",
        mensagem=(
            "Não foi possível acessar o banco de dados. "
            "Verifique as configurações do arquivo .env "
            "e se o servidor MySQL está funcionando."
        )
    ), 503


@app.errorhandler(500)
def erro_interno(error):
    app.logger.exception("Erro interno da aplicação.")

    return render_template(
        "erro.html",
        mensagem="Ocorreu um erro interno no servidor."
    ), 500


if __name__ == "__main__":
    app.run(debug=True)
