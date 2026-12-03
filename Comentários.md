# Devolutiva formativa — B4 da SA

**Estudante:** Tobias  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Sistema hospitalar  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivos analisados:** `models/paciente.py`, estrutura do projeto, scripts SQL e diretório `tests/`

## O que você já conseguiu desenvolver

Tobias, seu projeto mantém a organização modular identificada nas avaliações anteriores.

Nesta etapa, destaca-se a utilização da classe `SQLitePacienteRepository`, responsável por centralizar as operações relacionadas à persistência dos pacientes.

Essa abordagem permite separar as regras de negócio da maneira como os dados são armazenados.

Outro ponto interessante é a criação de registros de transações, permitindo acompanhar determinadas operações realizadas no sistema.

Pontos positivos identificados:

- Implementação do banco de dados SQLite.
- Utilização de uma classe específica para acesso aos registros.
- Desenvolvimento das operações INSERT, SELECT, UPDATE e DELETE.
- Organização das funções de cadastro e consulta.
- Tratamento de erros de integridade.
- Controle de duplicidade de CPF.
- Registro de operações na tabela `transacoes`.
- Separação entre modelos, rotas e acesso ao banco.
- Disponibilização de scripts SQL.
- Disponibilização de arquivos de testes automatizados.

## Comparação com a devolutiva anterior

### 1. Implementação do CRUD de pacientes — ATENDIDO

O repositório SQLite apresenta as quatro operações necessárias para gerenciamento dos registros.

### 2. Organização modular — MANTIDO

A estrutura permite desenvolver e testar as funcionalidades do banco independentemente da interface.

### 3. Validação das informações — EVOLUÇÃO IDENTIFICADA

O código apresenta mecanismos de validação e tratamento de duplicidades.

### 4. Testes automatizados — A DEMONSTRAR

O projeto possui arquivos destinados aos testes de pacientes, usuários, autenticação e operações web.

É necessário apresentar os resultados da execução desses testes.

## O que precisa ser corrigido e aprimorado

### 5. Conferir o registro das exclusões

O repositório registra a operação `EXCLUSAO` na tabela de transações.

Esse recurso permite acompanhar ações realizadas no sistema.

Entretanto, é importante verificar se o histórico permanece consistente após a exclusão definitiva de um paciente.

**Como melhorar:** executar uma exclusão utilizando dados fictícios e consultar posteriormente a tabela de transações.

O histórico deve registrar a operação sem armazenar informações pessoais desnecessárias.

### 6. Testar a atualização da estrutura do banco

O código consulta a tabela interna `sqlite_master` e contempla alterações na estrutura da tabela de transações.

Esse recurso permite identificar e adaptar determinadas estruturas existentes.

Para validar o comportamento, realize dois testes:

1. Inicializar a aplicação utilizando um banco vazio.
2. Inicializar utilizando uma versão anterior do banco de teste.

Verifique se as tabelas são criadas ou atualizadas corretamente, sem perda indevida ou duplicação dos registros.

### 7. Garantir o controle de acesso às operações

A existência de uma interface de autenticação não garante, isoladamente, que todas as operações estejam protegidas.

É necessário testar também solicitações realizadas diretamente às rotas.

Confira principalmente:

- Cadastro sem autenticação.
- Edição com sessão inválida.
- Exclusão sem autorização.
- Tentativas de modificar registros com identificadores inexistentes.
- Funcionamento das proteções CSRF.

### 8. Documentar o padrão de repositório

A utilização da classe `SQLitePacienteRepository` representa uma abordagem interessante de organização.

Procure documentar a responsabilidade dessa classe e explicar por que as operações SQL não precisam estar diretamente nas rotas Flask.

Essa separação facilita a manutenção, os testes e uma eventual substituição da tecnologia de banco.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar paciente fictício | O registro recebe um identificador próprio |
| Cadastrar CPF duplicado | A operação é rejeitada |
| Editar informações do paciente | O mesmo registro recebe os novos valores |
| Excluir paciente de teste | O registro deixa de aparecer nas consultas |
| Consultar a tabela de transações | As operações realizadas estão registradas |
| Inicializar uma base antiga de teste | A estrutura é atualizada corretamente |
| Acessar rota protegida sem autenticação | A solicitação é rejeitada |
| Executar a suíte de testes | Os resultados e eventuais falhas são registrados |

## Prioridades para a próxima versão

- [ ] Executar e documentar a suíte de testes.
- [ ] Demonstrar o funcionamento do repositório SQLite.
- [ ] Testar a atualização da estrutura do banco.
- [ ] Conferir os registros de auditoria.
- [ ] Revisar as permissões de acesso.
- [ ] Demonstrar a aplicação em ambiente limpo.

## Mensagem final

Tobias, seu projeto apresenta uma estrutura que permite testar as regras de negócio e as operações de banco independentemente da interface.

Essa organização é especialmente interessante porque aproxima o desenvolvimento de práticas utilizadas em aplicações profissionais.

Na apresentação final, aproveite essa característica para demonstrar uma regra de integridade e o teste correspondente.

Procure explicar também como a classe de repositório intermedeia a comunicação entre as funcionalidades da aplicação e o SQLite.

Mais importante do que apresentar uma grande quantidade de funcionalidades será demonstrar que você compreende as decisões adotadas durante o desenvolvimento.
