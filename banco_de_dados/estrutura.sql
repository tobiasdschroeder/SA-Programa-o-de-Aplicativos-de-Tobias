-- Estrutura permanente do sistema hospitalar usando SQLite.
-- Este arquivo é documentação do esquema utilizado pela aplicação.
-- A persistência real ocorre no arquivo configurado em instance/database.db.

-- Início da criação das estruturas permanentes.
BEGIN;

-- Tabela principal de pacientes com chave primária gerada pelo SQLite.
CREATE TABLE IF NOT EXISTS pacientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0),
    cpf TEXT NOT NULL UNIQUE,
    data_nascimento TEXT NOT NULL CHECK (
        length(data_nascimento) = 10
        AND data_nascimento GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
        AND date(data_nascimento, '+0 days') IS NOT NULL
        AND date(data_nascimento, '+0 days') = data_nascimento
    ),
    telefone TEXT NOT NULL CHECK (length(trim(telefone)) > 0),
    endereco TEXT NOT NULL CHECK (length(trim(endereco)) > 0),
    tipo_sanguineo TEXT CHECK (
        tipo_sanguineo IS NULL
        OR tipo_sanguineo IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')
    ),
    status TEXT NOT NULL CHECK (status IN ('ativo', 'inativo'))
);

-- Telefones não são únicos: podem ser compartilhados por familiares.
CREATE TABLE IF NOT EXISTS transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id INTEGER NOT NULL,
    operacao TEXT NOT NULL CHECK (
        operacao IN ('CADASTRO', 'ATUALIZACAO', 'INATIVACAO', 'EXCLUSAO')
    ),
    registrada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Cadastro público ou autenticado usa a mesma estrutura persistente.
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    usuario TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_pacientes_status ON pacientes(status);
CREATE INDEX IF NOT EXISTS idx_transacoes_paciente ON transacoes(paciente_id);

COMMIT;
