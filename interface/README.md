# Interface do Nexo Hospitalar

## Integração atual

A interface ativa é renderizada pelo Flask com Jinja. Os templates estão em
`interface/templates/` e os recursos visuais em `interface/static/`.

- `base_flask.html`: estrutura comum, cabeçalho e navegação.
- `login_flask.html`: autenticação da sessão.
- `cadastro_usuario_flask.html`: cadastro público de contas.
- `dashboard_flask.html`: página inicial autenticada.
- `pacientes_flask.html`: cadastro, consulta, listagem, edição e exclusão de pacientes.
- `perfil_flask.html`: consulta e atualização da conta autenticada.
- `errors/`: páginas 403, 404 e 500.

Os estilos ativos ficam em `interface/static/css/`. O JavaScript ativo está em
`interface/static/js/script.js`. Os formulários enviam dados às rotas Flask e
incluem o token CSRF gerado pela aplicação.

## Arquivos legados

Na raiz da pasta `interface/`, os arquivos `index.html`, `style.css` e
`script.js` pertencem ao protótipo estático anterior. Eles não são carregados
por `app.py` e não representam a interface integrada atual. Mantê-los é útil
como referência histórica, mas não devem ser usados como ponto de entrada.

## Execução

Inicie a aplicação pela raiz do projeto:

```bash
python app.py
```

Acesse a página indicada pelo terminal com um navegador. Use apenas dados
fictícios durante testes e desenvolvimento.