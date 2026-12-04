Ajustes importantes

1 - Completar a edicao dos pacientes

A tela de atualizacao nao permite alterar o endereco nem o tipo sanguineo.

Como corrigir: adicionar esses campos ao formulario e envia-los junto das outras informacoes.

2 - Corrigir a data de nascimento na edicao

A data aparece no formato "DD/MM/AAAA", mas o campo de data do HTML espera "AAAA-MM-DD". Isso pode impedir a data de aparecer ou ser editada corretamente.

Como corrigir: converter a data para o formato "AAAA-MM-DD" dentro do campo de edicao.

3 - Padronizar a criacao de usuarios

Atualmente, qualquer visitante pode criar uma conta pela pagina de cadastro. Porem, o README informa que apenas usuarios autenticados podem cadastrar novas contas.

Como corrigir: escolher uma das opcoes:

Permitir cadastros publicos e atualizar o README.
Permitir cadastros somente para usuarios autenticados e ajustar a rota.

4 - Completar os scripts SQL

Os arquivos SQL criam as tabelas de pacientes e transacoes, mas nao incluem a tabela de usuarios.

Como corrigir: adicionar a tabela "usuarios" aos scripts SQL e mante-los iguais ao banco criado pelo Python.

Documentacao que precisa ser atualizada

5 - Atualizar o README principal

O README ainda fala sobre uma versao antiga do projeto em que o sistema funcionava apenas pelo terminal e nao havia Flask, autenticacao ou interface integrada.

Como corrigir: explicar a estrutura atual com "app.py", "models", "routes", templates e banco em "instance/database.db".

6 - Atualizar o README da interface

O documento da interface tambem descreve arquivos e funcionalidades que ja nao existem, como o antigo sistema de terminal e o arquivo "login.html" sem autenticacao.

Como corrigir: explicar somente os templates Flask e os arquivos CSS e JavaScript ativos.

7 - Organizar os arquivos antigos da interface

A pasta "interface" ainda possui arquivos antigos na raiz: "index.html", "style.css" e "script.js". Eles podem confundir quem estiver analisando o projeto.

Como corrigir: remover esses arquivos caso nao sejam utilizados ou deixar claro no README que sao apenas arquivos legados.

Outros ajustes

Revisar os nomes e comentarios que dizem que o cadastro de usuario e administrativo, porque hoje ele tambem pode ser publico.

Revisar a criacao da variavel global "app" em "app.py", pois ela so aparece quando existem determinadas configuracoes de ambiente.

Limpar pequenos avisos do Pylance relacionados a nomes de parametros nao utilizados.

O que ja esta correto

Senhas protegidas por hash.
Protecao CSRF nos formularios.
Rotas protegidas por login.
Validacao de CPF, telefone e data.
Cadastro, consulta, edicao e exclusao de pacientes.
Bloqueio da exclusao permanente de pacientes ativos.
Uso de consultas parametrizadas.
Registro de operacoes no banco.
Testes usando dados ficticios e bancos temporarios.

Registro da correção — 04/12/2026

Prioridade alta: corrigida a edição de pacientes. O formulário agora contém endereço e tipo sanguíneo, e a data de nascimento é enviada ao campo HTML no formato ISO AAAA-MM-DD. Foi incluído um teste web específico para esses campos.

Prioridade alta: definida a política de usuários. O primeiro usuário continua público; ao já existir pelo menos uma conta, o acesso a /usuarios/cadastrar exige login e a documentação já apresenta essa regra no README.

Prioridade média: adicionada a tabela usuarios aos scripts SQL de estrutura e CRUD, mantendo a mesma configuração usada pelo UsuarioRepository (incluindo senha_hash e ativo).

Prioridade média: atualizados o README principal e o README da interface para a arquitetura Flask atual, os templates, os recursos estáticos e o banco instance/database.db. Os arquivos antigos da raiz da interface foram mantidos somente como legados e claramente identificados.

Prioridade média: a instância global app em app.py agora é criada sempre pela factory create_app(), em vez de depender das variáveis de ambiente.

Comentários sobre cadastro administrativo foram ajustados para refletir que o primeiro cadastro é público e os posteriores exigem sessão.

Resultado do reteste:
- Suíte completa: 36 testes aprovados (anteriormente 35), com execução em ambiente Python/venv configurado.
- Diagnósticos Pylance: nenhum erro encontrado na workspace.

Pendências:
- Não foi removida a pasta ou os arquivos legados da raiz da interface; eles foram mantidos para referência histórica, porque a revisão permitiu remover ou deixar claro no README. O README já deixa claro que não são utilizados pela aplicação atual.
- Não foram realizadas alterações visuais além do preenchimento necessário da edição.
- Não foi feito teste automatizado específico para execução dos scripts SQL em um banco vazio; a existência das tabelas continua coberta pelo repositório Python no teste de banco temporário.