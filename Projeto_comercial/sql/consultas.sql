
-- Produtos
SELECT
    p.id_produto,
    p.nome_produto,
    c.categoria,
    p.preco_unit
FROM produtos AS p
INNER JOIN categorias AS c
    ON c.id_categoria = p.id_categoria
ORDER BY p.nome_produto;


-- Clientes
SELECT
    id_cliente,
    nome,
    sobrenome,
    email
FROM clientes
ORDER BY nome, sobrenome;


-- Pedidos
SELECT
    p.id_pedido,
    p.data_pedido,
    p.valor_total,
    c.nome,
    c.sobrenome
FROM pedidos AS p
INNER JOIN clientes AS c
    ON c.id_cliente = p.id_cliente
ORDER BY p.id_pedido DESC;


-- Relatório de faturamento
SELECT
    COUNT(*) AS total_pedidos,
    COALESCE(SUM(valor_total), 0) AS faturamento
FROM pedidos;
