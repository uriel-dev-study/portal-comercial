
# Portal Comercial

Sistema de consulta de dados comerciais desenvolvido com:

- Python
- Flask
- MySQL
- HTML
- CSS

## 1. Criar ambiente virtual

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 2. Instalar dependências

```bash
pip install -r requirements.txt
```

## 3. Configurar o banco

Crie o arquivo `.env` na raiz do projeto.

Configure:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=banco_v3
DB_USER=usuario_portal
DB_PASSWORD=sua_senha
FLASK_SECRET_KEY=sua_chave_secreta
```

Certifique-se de que o banco MySQL esteja funcionando e que as tabelas necessárias existam.

## 4. Executar a aplicação

```bash
flask --app app run --debug
```

Acesse:

http://127.0.0.1:5000

## 5. Executar testes

```bash
pytest -v
```

## Observações

- O projeto utiliza consultas SQL manuais.
- As credenciais ficam no arquivo `.env`.
- Não publique o arquivo `.env`.
- O modo debug deve ser utilizado somente durante o desenvolvimento.

portal_comercial/
│
├── .env
├── .env.example
├── .gitignore
├── app.py
├── conexao.py
├── projeto_completo.txt
├── README.md
├── requirements.txt
│
├── sql/
│   └── consultas.sql
│
├── static/
│   └── style.css
│
├── templates/
│   ├── base.html
│   ├── erro.html
│   ├── index.html
│   ├── pedido_detalhe.html
│   ├── sobre.html
│   └── tabela.html
│
└── tests/
    └── test_portal.py
