# EXPLICAÇÃO COMPLETA DO SISTEMA HOSPITALAR

## Etapa 1 — Visão geral

O projeto é uma aplicação web desenvolvida em Python com Flask. Ela organiza usuários autenticados e registros de pacientes em um banco SQLite persistente. As principais camadas são configuração, inicialização da aplicação, rotas, modelos, templates, arquivos estáticos e testes.

```text
Navegador
  → templates Jinja e formulários HTML
  → rotas Flask
  → PacienteManager / UsuarioRepository
  → banco SQLite
  → resultado exibido na interface
```

## Etapa 2 — Inicialização

O arquivo `app.py` contém a função `create_app()`. Essa função cria a instância Flask, define os diretórios de templates e arquivos estáticos, carrega `Config` e instancia os repositórios.

A aplicação pode ser iniciada diretamente pelo bloco `if __name__ == '__main__'`. Em ambientes WSGI, a instância global `app` é criada quando a chave secreta ou o modo de desenvolvimento estão configurados.

## Etapa 3 — Configuração e banco

`config.py` centraliza a chave secreta, proteção dos cookies, duração da sessão e o caminho do banco.

`database.py` usa o arquivo SQLite em `instance/database.db`, cria a pasta automaticamente e abre cada conexão com timeout. O gerenciador ativa transações, chaves estrangeiras e fecha a conexão ao fim da operação.

O arquivo persistente não é perdido ao reiniciar o programa.

## Etapa 4 — Usuários e autenticação

`models/usuario.py` cria e mantém a tabela `usuarios`. Senhas são convertidas em hash pelo Werkzeug e nunca são armazenadas em texto puro.

`routes/auth.py` implementa:

- cadastro de usuário;
- login e logout;
- proteção de páginas por sessão;
- edição e exclusão de perfil;
- geração e validação de tokens CSRF.

Um usuário precisa estar autenticado para acessar operações protegidas. O primeiro cadastro continua público por regra da aplicação.

## Etapa 5 — Pacientes

`models/paciente.py` concentra validações e persistência dos pacientes.

Os dados são normalizados por validadores antes de serem enviados ao banco. Isso inclui nome, CPF, data de nascimento, telefone, endereço, tipo sanguíneo e status.

A classe `Paciente` representa um registro validado e oferece:

- `to_dict()` para dados exibidos pela interface;
- `to_record()` para dados armazenados no SQLite.

`SQLitePacienteRepository` cria e migra tabelas, executa consultas parametrizadas e registra transações.

`PacienteManager` coordena a lógica de negócio, consulta por ID ou CPF, cadastro, atualização, desativação e exclusão permanente.

## Etapa 6 — CRUD e auditoria

O cadastro não exige ID manual: o SQLite gera o ID e o repositório utiliza `cursor.lastrowid`.

Edição e exclusão verificam o número de registros afetados com `rowcount`. Assim, um ID inexistente não gera alteração nem auditoria.

Cada operação e seu registro em `transacoes` são executados dentro da mesma conexão/transação. Falhas fazem com que SQLite reverta todas as alterações relacionadas.

A tabela `transacoes` guarda `paciente_id`, operação e data/hora. O histórico permanece após a exclusão do paciente.

## Etapa 7 — Banco de dados

`banco_de_dados/estrutura.sql` documenta a estrutura criada pela aplicação.

A tabela `pacientes` possui:

- chave primária `id` com autoincremento;
- CPF único existente;
- campos obrigatórios protegidos por `NOT NULL`;
- tipo sanguíneo restrito aos valores válidos;
- status limitado a `ativo` ou `inativo`;
- data numérica no formato `YYYY-MM-DD`;
- validação real da data por meio da função `date()`.

A tabela `transacoes` possui chave primária própria e `paciente_id` obrigatório.

`banco_de_dados/crud.sql` apresenta os comandos parametrizados de cadastro, consulta geral, consulta individual, edição e exclusão.

## Etapa 8 — Migração e compatibilidade

Na inicialização do repositório, índices antigos são removidos sem apagar tabelas ou registros.

Quando necessário, a tabela antiga `transacoes` é recriada com `paciente_id NOT NULL` e os registros válidos são copiados antes da tabela antiga ser removida.

Esse processo permite atualizar instalações existentes sem exigir recreação manual do banco.

## Etapa 9 — Rotas do sistema

`routes/__init__.py` registra os blueprints de autenticação, dashboard e pacientes.

`routes/dashboard.py` decide o destino inicial e apresenta o painel protegido.

`routes/pacientes.py` recebe formulários, aplica os métodos do gerenciador e envia mensagens Flask aos templates.

A aplicação também oferece compatibilidade para `/index.html`.

## Etapa 10 — Templates Jinja

`interface/templates/base_flask.html` define o HTML comum, folhas de estilo e inclusão do JavaScript.

Os templates específicos estendem essa base e alternam partes da interface:

- `login_flask.html`: credenciais e cadastro;
- `cadastro_usuario_flask.html`: nova conta;
- `perfil_flask.html`: edição e exclusão da própria conta;
- `dashboard_flask.html`: painel de operações;
- `pacientes_flask.html`: todas as telas de pacientes;
- arquivos em `errors/`: respostas para erros HTTP.

Os templates também exibem mensagens temporárias enviadas pela função `flash()`.

## Etapa 11 — Interface visual

Os arquivos CSS ativos estão em `interface/static/css`:

- `style.css`: identidade visual e estrutura geral;
- `dashboard.css`: sidebar, topbar e layout principal;
- `components.css`: formulários, botões, tabelas e cartões;
- `pacientes.css`: operações e listas de pacientes;
- `login.css`: tela de acesso e mensagens.

`interface/static/js/script.js` está disponível para comportamentos futuros ou scripts compartilhados. Atualmente não contém implementação ativa.

Os arquivos vazios diretamente em `interface/index.html`, `interface/style.css` e `interface/script.js` são vestígios do protótipo legado e não são usados pela aplicação Flask atual.

## Etapa 12 — Proteção CSRF

Antes de qualquer operação que altere dados, `app.py` verifica o token CSRF recebido no formulário.

`routes/auth.py` mantém um token dentro da sessão e compara o valor enviado com o armazenado usando `hmac.compare_digest()`.

Operações POST inválidas ou sem token são bloqueadas.

## Etapa 13 — Testes

Os testes usam bancos temporários e dados fictícios.

A cobertura inclui:

- autenticação;
- login e logout;
- cadastro e perfil;
- validação de CPF e datas;
- criação e consulta de pacientes;
- atualização, desativação e exclusão;
- persistência após recriar os repositórios;
- telefones compartilhados;
- migração de banco legado;
- consistência da auditoria;
- rollback em falha de auditoria;
- IDs inexistentes.

## Etapa 14 — Fluxo completo de uma operação

Exemplo de cadastro de paciente:

1. O usuário envia o formulário HTML.
2. O navegador inclui o token CSRF.
3. Flask verifica CSRF no `before_request`.
4. A rota de pacientes coleta e normaliza os campos.
5. `PacienteManager` valida dados e regras de negócio.
6. `SQLitePacienteRepository` executa o INSERT parametrizado.
7. O banco gera o ID com `lastrowid`.
8. Uma linha é inserida em `transacoes` na mesma transação.
9. A transação é confirmada.
10. O template recebe uma mensagem de sucesso ou erro.

Se uma inserção de auditoria falhar, o cadastro também é revertido pelo mesmo contexto de transação.

## Etapa 15 — Execução do projeto

Instale as dependências:

```text
pip install -r requirements.txt
```

Configure as variáveis de ambiente necessárias e execute:

```text
python app.py
```

Execute os testes:

```text
python -m unittest discover -s tests -v
```

## Etapa 16 — Regras de manutenção

- Não inclua SQL concatenando valores fornecidos pelo usuário.
- Mantenha validações no Python e restrições essenciais no banco.
- Teste alterações em banco temporário antes do banco real.
- Não apague `instance/database.db` em produção.
- Preserve o CPF conforme as regras existentes.
- Antes de mudar o banco, mantenha compatibilidade com dados antigos.
