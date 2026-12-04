-- CRUD parametrizado de usuários.
-- A senha deve ser armazenada pela aplicação como hash (senha_hash).
INSERT INTO usuarios (nome, usuario, senha_hash, ativo)
VALUES (:nome, :usuario, :senha_hash, :ativo);

SELECT id, nome, usuario, ativo FROM usuarios;

UPDATE usuarios
SET nome = :nome, usuario = :usuario, senha_hash = :senha_hash
WHERE id = :id;

DELETE FROM usuarios WHERE id = :id;

-- CRUD parametrizado da entidade pacientes.
-- Os parâmetros com ':' devem ser enviados em um dicionário pela aplicação.

-- CREATE: o SQLite gera automaticamente o ID da chave primária.
-- Bloco CREATE: a chave id é gerada pelo SQLite e não deve ser fornecida pelo usuário.
INSERT INTO pacientes
(nome, cpf, data_nascimento, telefone, endereco, tipo_sanguineo, status)
VALUES
(:nome, :cpf, :data_nascimento, :telefone, :endereco, :tipo_sanguineo, :status);

-- Auditoria do cadastro (registro inserido após confirmar o cadastro).
INSERT INTO transacoes (paciente_id, operacao)
VALUES (:paciente_id, 'CADASTRO');

-- READ: consulta geral, ordenada pela chave primária.
SELECT id, nome, cpf, data_nascimento, telefone, endereco, tipo_sanguineo, status
FROM pacientes
ORDER BY id;

-- READ: consulta individual por ID.
SELECT id, nome, cpf, data_nascimento, telefone, endereco, tipo_sanguineo, status
FROM pacientes
WHERE id = :id;

-- UPDATE: edição parametrizada. Não altera o ID do registro.
UPDATE pacientes
SET nome = :nome,
    cpf = :cpf,
    data_nascimento = :data_nascimento,
    telefone = :telefone,
    endereco = :endereco,
    tipo_sanguineo = :tipo_sanguineo,
    status = :status
WHERE id = :id;

-- Auditoria da edição.
INSERT INTO transacoes (paciente_id, operacao)
VALUES (:id, 'ATUALIZACAO');

-- DELETE: exclusão permanente somente de um paciente existente.
-- O registro de auditoria deve ser criado antes da exclusão do paciente.
INSERT INTO transacoes (paciente_id, operacao)
VALUES (:id, 'EXCLUSAO');

DELETE FROM pacientes
WHERE id = :id;
