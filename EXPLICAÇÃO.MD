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

## Etapa 15 — Instalação completa em outro computador (Windows)

A aplicação usa Python, Flask, Werkzeug, SQLite e pytest. O Python precisa ser instalado primeiro. `pip` é o instalador de bibliotecas do Python e não precisa ser instalado separadamente se o instalador oficial do Python já tiver sido instalado corretamente.

### 15.1 — Instalar o Python

1. Baixe o Python em https://www.python.org/downloads/.
2. Execute o instalador.
3. Marque a opção **Add python.exe to PATH**.
4. Conclua a instalação.
5. Feche e abra novamente o Prompt de Comando (CMD).

Verifique a instalação:

```bat
python --version
pip --version
```

Se `python` não funcionar, tente:

```bat
py --version
py -m pip --version
```

Os exemplos abaixo podem usar `python`; caso esse comando não exista no CMD, substitua `python` por `py` e `python -m pip` por `py -m pip`.

Não execute `pip install python`, pois Python não deve ser instalado como uma biblioteca do pip. Instale o programa Python pelo instalador oficial e depois use o pip para instalar as bibliotecas do projeto.

### 15.2 — Copiar ou baixar o projeto

Coloque os arquivos do projeto em uma pasta local. No CMD, acesse a pasta que contém `app.py`, por exemplo:

```bat
cd /d "C:\CAMINHO\DA\PASTA\SA-Programa-o-de-Aplicativos-de-Tobias"
```

Confirme que o projeto foi encontrado:

```bat
dir
```

A pasta precisa mostrar arquivos como `app.py`, `requirements.txt`, `config.py`, `database.py` e as pastas `routes`, `models` e `interface`.

### 15.3 — Criar e ativar um ambiente virtual

Um ambiente virtual evita que as bibliotecas de projetos diferentes sejam misturadas.

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Quando o ambiente estiver ativo, o início da linha do CMD mostrará `(.venv)`. Em cada novo CMD, o ambiente precisa ser ativado novamente:

```bat
.venv\Scripts\activate.bat
```

Para desativar:

```bat
deactivate
```

### 15.4 — Instalar as bibliotecas necessárias

Todas as bibliotecas já estão listadas em `requirements.txt`. Instale-as uma única vez dentro do ambiente virtual:

```bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

As dependências principais são:

- **Flask**: servidor web, rotas, sessões, formulários, templates e respostas HTTP;
- **Werkzeug**: recursos usados pelo Flask, incluindo proteção de senhas e utilitários HTTP;
- **pytest**: execução alternativa dos testes automatizados;
- **SQLite**: banco de dados usado pelo sistema e já incluído na biblioteca padrão do Python, portanto não exige instalação separada;
- **Jinja** e outras dependências auxiliares: são instaladas automaticamente junto com Flask.

Bibliotecas que podem ser instaladas individualmente, caso seja necessário, são:

```bat
python -m pip install "Flask>=3.0,<4.0"
python -m pip install "Werkzeug>=3.0,<4.0"
python -m pip install "pytest>=8.0,<9.0"
```

Normalmente, não é necessário executar esses três comandos separados: o arquivo `requirements.txt` instala tudo.

Para confirmar as bibliotecas instaladas:

```bat
python -m pip show Flask
python -m pip show Werkzeug
python -m pip show pytest
python -m pip freeze
```

## Etapa 16 — Configuração antes de iniciar

O sistema cria automaticamente o banco SQLite em `instance\database.db` e cria a pasta `instance` caso ela não exista.

Para executar no ambiente local de desenvolvimento, configure a chave secreta no CMD:

```bat
set FLASK_SECRET_KEY=troque-esta-chave-por-uma-chave-local-segura
set FLASK_ENV=development
```

A variável `FLASK_SECRET_KEY` é usada para assinar os cookies da sessão. Não use a chave padrão em um servidor público e não compartilhe uma chave real com outras pessoas.

A variável `DATABASE_PATH` é opcional. Para usar um banco diferente da pasta padrão:

```bat
set DATABASE_PATH=C:\caminho\completo\banco.db
```

Para verificar as variáveis configuradas no CMD:

```bat
echo %FLASK_SECRET_KEY%
echo %FLASK_ENV%
echo %DATABASE_PATH%
```

No Prompt de Comando, essas configurações valem apenas para a sessão atual. Elas devem ser configuradas novamente ao abrir outro CMD.

## Etapa 17 — Iniciar o sistema

Dentro da pasta do projeto e com o ambiente virtual ativo:

```bat
python app.py
```

O terminal mostrará um endereço local semelhante a:

```text
http://127.0.0.1:5000
```

Abra esse endereço no navegador. Não feche o CMD enquanto estiver usando o sistema.

Para parar o servidor, pressione `CTRL+C` no CMD.

Para iniciar novamente em outra sessão:

```bat
cd /d "C:\CAMINHO\DA\PASTA\SA-Programa-o-de-Aplicativos-de-Tobias"
.venv\Scripts\activate.bat
set FLASK_SECRET_KEY=troque-esta-chave-por-uma-chave-local-segura
set FLASK_ENV=development
python app.py
```

## Etapa 18 — Usar o sistema pela primeira vez

1. Abra `http://127.0.0.1:5000` ou o endereço exibido pelo Flask.
2. A aplicação abrirá a página de login ou redirecionará para o cadastro público, conforme o estado inicial.
3. Crie o primeiro usuário com nome de usuário e senha válidos.
4. Após autenticar, acesse o painel inicial.
5. Use o menu para cadastrar, listar, consultar, editar, desativar ou excluir pacientes.

Comportamento importante:

- o primeiro usuário pode ser criado pelo fluxo público;
- contas posteriores exigem uma sessão autenticada;
- a senha é armazenada usando hash e não é salva em texto puro;
- operações administrativas precisam do token CSRF incluído automaticamente pelos formulários;
- a exclusão permanente só deve ser feita com cuidado;
- os dados são persistidos no SQLite e continuam após fechar o servidor;
- não apague `instance\database.db` enquanto estiver testando dados que devem ser preservados.

## Etapa 19 — Executar testes

Para executar todos os testes com pytest:

```bat
pytest -v
```

Para executar a descoberta padrão de testes com unittest:

```bat
python -m unittest discover -s tests -v
```

Os testes usam bancos temporários e não devem alterar os dados reais do usuário. Se um teste falhar, leia a primeira mensagem de erro completa no terminal e execute novamente depois de corrigir o problema.

## Etapa 20 — Comandos úteis de manutenção

Atualizar o pip:

```bat
python -m pip install --upgrade pip
```

Reinstalar todas as dependências:

```bat
python -m pip install --force-reinstall -r requirements.txt
```

Verificar arquivos e localização atual:

```bat
dir
cd
```

Excluir o ambiente virtual antigo e criar um novo:

```bat
deactivate
rmdir /s /q .venv
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

O comando `rmdir` apaga o ambiente virtual, não apaga o banco de dados nem o código-fonte.

## Etapa 21 — Solução de problemas

### `python` não é reconhecido

Instale o Python e marque **Add python.exe to PATH**, reinicie o CMD e tente:

```bat
py --version
py -m pip --version
```

Se funcionar, use `py` no lugar de `python`, por exemplo:

```bat
py -m venv .venv
py app.py
```

### `pip` não é reconhecido

Use o pip associado ao Python:

```bat
python -m pip install -r requirements.txt
```

### `No module named flask`

Confirme que o ambiente foi ativado e execute:

```bat
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python app.py
```

### `Port 5000 is in use` ou porta ocupada

Feche outro servidor Flask que esteja em execução ou altere temporariamente o comando no código para usar outra porta. Uma alternativa é encerrar processos existentes no gerenciador de tarefas do Windows.

### Página não abre no navegador

Confirme que o servidor continua aberto no CMD e que o endereço é exatamente o mostrado no terminal. Normalmente será `http://127.0.0.1:5000`.

### Banco de dados não abre ou causa erro de acesso

Confirme que a pasta `instance` existe e que o Windows não bloqueou a pasta do projeto. Não abra o mesmo banco SQLite em vários programas que possam impedir o acesso.

### Configuração perdida ao abrir outro CMD

Ative o ambiente virtual e configure novamente:

```bat
.venv\Scripts\activate.bat
set FLASK_SECRET_KEY=troque-esta-chave-por-uma-chave-local-segura
set FLASK_ENV=development
python app.py
```

## Etapa 22 — Uso seguro em ambiente real

- Use uma chave secreta longa e aleatória para `FLASK_SECRET_KEY`.
- Nunca exponha o servidor com `app.run(debug=True)` em uma rede pública.
- Não use dados reais de pacientes durante testes escolares.
- Configure HTTPS e um servidor de produção antes de publicar dados sensíveis.
- Faça cópia de segurança de `instance\database.db` antes de atualizar ou restaurar o sistema.
- Não compartilhe senhas nem a chave secreta da aplicação.

## Resumo rápido de execução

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
