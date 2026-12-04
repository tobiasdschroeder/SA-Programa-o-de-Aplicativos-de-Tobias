"""Validações, entidade, persistência e casos de uso do módulo de pacientes."""

import re
import sqlite3
from datetime import date, datetime

from database import database_connection


STATUS_ATIVO = "ativo"
STATUS_INATIVO = "inativo"
TIPOS_SANGUINEOS = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
CAMPOS_CADASTRO = {"nome", "cpf", "data_nascimento", "telefone", "endereco", "tipo_sanguineo"}
CAMPOS_ATUALIZACAO = CAMPOS_CADASTRO | {"status"}


def validar_texto(valor, campo):
    texto = str(valor).strip() if valor is not None else ""
    if not texto:
        raise ValueError(f"{campo} é obrigatório.")
    return texto


def validar_cpf(valor):
    if valor is None:
        raise ValueError("CPF é obrigatório.")
    texto = str(valor).strip()
    if not re.fullmatch(r"(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})", texto):
        raise ValueError("CPF inválido. Use 11 dígitos ou 999.999.999-99.")
    return re.sub(r"\D", "", texto)


def validar_data(valor):
    if valor is None:
        raise ValueError("Data de nascimento é obrigatória.")
    if isinstance(valor, datetime):
        data = valor.date()
    elif isinstance(valor, date):
        data = valor
    else:
        texto = str(valor).strip()
        if re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", texto):
            formato = "%d/%m/%Y"
        elif re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", texto):
            formato = "%Y-%m-%d"
        else:
            raise ValueError("Data inválida. Use DD/MM/AAAA ou AAAA-MM-DD.")
        try:
            data = datetime.strptime(texto, formato).date()
        except ValueError:
            raise ValueError("Data inválida. Informe uma data existente.")
    if data > date.today():
        raise ValueError("Data de nascimento não pode ser futura.")
    return data


def validar_telefone(valor):
    if valor is None:
        raise ValueError("Telefone é obrigatório.")
    texto = str(valor).strip()
    padrao = r"(?:[0-9]{10,11}|\([0-9]{2}\) ?[0-9]{4,5}-[0-9]{4}|[0-9]{2} ?[0-9]{4,5}-[0-9]{4})"
    if not re.fullmatch(padrao, texto):
        raise ValueError("Telefone inválido. Informe DDD e número em formato válido.")
    telefone = re.sub(r"\D", "", texto)
    if telefone == telefone[0] * len(telefone):
        raise ValueError("Telefone inválido.")
    return telefone


def validar_tipo_sanguineo(valor):
    if valor is None or not str(valor).strip():
        return None
    tipo = str(valor).strip().upper()
    if tipo not in TIPOS_SANGUINEOS:
        raise ValueError("Tipo sanguíneo inválido.")
    return tipo


def validar_status(valor):
    status = str(valor).strip().lower() if valor is not None else ""
    if status not in {STATUS_ATIVO, STATUS_INATIVO}:
        raise ValueError("Status deve ser 'ativo' ou 'inativo'.")
    return status


def validar_inteiro(valor):
    texto = str(valor).strip()
    if not re.fullmatch(r"[0-9]+", texto) or int(texto) <= 0:
        raise ValueError("Informe um número inteiro positivo.")
    return int(texto)


class Paciente:
    # Agrupa os dados validados e fornece representações para tela e banco.
    def __init__(self, paciente_id, nome, cpf, data_nascimento, telefone, endereco,
        tipo_sanguineo=None, status=STATUS_ATIVO):
        self.id = validar_inteiro(paciente_id)
        self.nome = validar_texto(nome, "Nome completo")
        self.cpf = validar_cpf(cpf)
        self.data_nascimento = validar_data(data_nascimento)
        self.telefone = validar_telefone(telefone)
        self.endereco = validar_texto(endereco, "Endereço")
        self.tipo_sanguineo = validar_tipo_sanguineo(tipo_sanguineo)
        self.status = validar_status(status)

    @property
    def idade(self):
        hoje = date.today()
        idade = hoje.year - self.data_nascimento.year
        if (hoje.month, hoje.day) < (self.data_nascimento.month, self.data_nascimento.day):
            idade -= 1
        return idade

    def to_dict(self):
        return {
            "id": self.id, "nome": self.nome, "cpf": self.cpf,
            "data_nascimento": self.data_nascimento.strftime("%d/%m/%Y"),
            "data_nascimento_iso": self.data_nascimento.isoformat(),
            "telefone": self.telefone, "endereco": self.endereco,
            "tipo_sanguineo": self.tipo_sanguineo, "status": self.status,
            "idade": self.idade,
        }

    def to_record(self):
        return {
            "id": self.id, "nome": self.nome, "cpf": self.cpf,
            "data_nascimento": self.data_nascimento.isoformat(),
            "telefone": self.telefone, "endereco": self.endereco,
            "tipo_sanguineo": self.tipo_sanguineo, "status": self.status,
        }


class SQLitePacienteRepository:
    # Persiste pacientes e registra uma trilha das operações realizadas.
    def __init__(self, caminho=None):
        self.caminho = caminho
        self._inicializar()

    def _conectar(self):
        return database_connection(caminho=self.caminho)

    def _inicializar(self):
        with self._conectar() as conexao:
            conexao.execute("DROP INDEX IF EXISTS uq_pacientes_telefone_ativo")
            conexao.execute("DROP INDEX IF EXISTS idx_pacientes_cpf")

            conexao.execute("""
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
                        tipo_sanguineo IS NULL OR tipo_sanguineo IN
                        ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')
                    ),
                    status TEXT NOT NULL CHECK (status IN ('ativo', 'inativo'))
                )
            """)

            existe_transacoes = conexao.execute("""
                SELECT 1 FROM sqlite_master
                WHERE type = 'table' AND name = 'transacoes'
            """).fetchone()

            if existe_transacoes:
                colunas = conexao.execute("PRAGMA table_info(transacoes)").fetchall()
                definicao = conexao.execute("""
                    SELECT sql FROM sqlite_master
                    WHERE type = 'table' AND name = 'transacoes'
                """).fetchone()
                sql_definicao = (definicao[0] if definicao else "").upper()
                precisa_recriar = any(
                    coluna[1] == "paciente_id" and coluna[3] == 0
                    for coluna in colunas
                ) or "CHECK" not in sql_definicao
            else:
                precisa_recriar = False

            if precisa_recriar:
                conexao.execute("ALTER TABLE transacoes RENAME TO transacoes_legacy")
                conexao.execute("""
                    CREATE TABLE transacoes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        paciente_id INTEGER NOT NULL,
                        operacao TEXT NOT NULL CHECK (
                            operacao IN ('CADASTRO', 'ATUALIZACAO', 'INATIVACAO', 'EXCLUSAO')
                        ),
                        registrada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conexao.execute("""
                    INSERT INTO transacoes (id, paciente_id, operacao, registrada_em)
                    SELECT id, paciente_id, operacao, registrada_em
                    FROM transacoes_legacy
                    WHERE paciente_id IS NOT NULL
                """)
                conexao.execute("DROP TABLE transacoes_legacy")
            else:
                conexao.execute("""
                    CREATE TABLE IF NOT EXISTS transacoes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        paciente_id INTEGER NOT NULL,
                        operacao TEXT NOT NULL CHECK (
                            operacao IN ('CADASTRO', 'ATUALIZACAO', 'INATIVACAO', 'EXCLUSAO')
                        ),
                        registrada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )
                """)

            conexao.execute("CREATE INDEX IF NOT EXISTS idx_pacientes_status ON pacientes(status)")
            conexao.execute("CREATE INDEX IF NOT EXISTS idx_transacoes_paciente ON transacoes(paciente_id)")

    def listar(self):
        with self._conectar() as conexao:
            return [dict(registro) for registro in conexao.execute("SELECT * FROM pacientes ORDER BY id")]

    def listar_transacoes(self):
        with self._conectar() as conexao:
            return [dict(registro) for registro in conexao.execute(
                "SELECT id, paciente_id, operacao, registrada_em FROM transacoes ORDER BY id"
            )]

    def ultimo_id(self):
        with self._conectar() as conexao:
            registro = conexao.execute("SELECT COALESCE(MAX(seq), 0) FROM sqlite_sequence WHERE name = 'pacientes'").fetchone()
            return registro[0]

    def salvar(self, registro, operacao):
        with self._conectar() as conexao:
            if operacao == "CADASTRO":
                cursor = conexao.execute("""
                    INSERT INTO pacientes (nome, cpf, data_nascimento, telefone, endereco, tipo_sanguineo, status)
                    VALUES (:nome, :cpf, :data_nascimento, :telefone, :endereco, :tipo_sanguineo, :status)
                """, registro)
                paciente_id = cursor.lastrowid
            else:
                cursor = conexao.execute("""
                    UPDATE pacientes SET nome=:nome, cpf=:cpf, data_nascimento=:data_nascimento,
                    telefone=:telefone, endereco=:endereco, tipo_sanguineo=:tipo_sanguineo, status=:status
                    WHERE id=:id
                """, registro)
                if cursor.rowcount == 0:
                    raise ValueError("Paciente não encontrado para persistir a alteração.")
                paciente_id = registro["id"]
            conexao.execute(
                "INSERT INTO transacoes (paciente_id, operacao) VALUES (?, ?)",
                (paciente_id, operacao),
            )
            return paciente_id

    def excluir(self, paciente_id):
        with self._conectar() as conexao:
            cursor = conexao.execute("DELETE FROM pacientes WHERE id = ?", (int(paciente_id),))
            if cursor.rowcount == 0:
                raise ValueError("Paciente não encontrado para exclusão.")
            conexao.execute(
                "INSERT INTO transacoes (paciente_id, operacao) VALUES (?, 'EXCLUSAO')",
                (int(paciente_id),),
            )


class PacienteManager:
    # Coordena validação, regras de negócio e chamadas ao repositório.
    def __init__(self, repositorio=None):
        self.repositorio = repositorio or SQLitePacienteRepository()
        self.pacientes = [Paciente(r["id"], r["nome"], r["cpf"], r["data_nascimento"], r["telefone"], r["endereco"], r["tipo_sanguineo"], r["status"]) for r in self.repositorio.listar()] 

    def _novo_id(self):
        ids = {paciente.id for paciente in self.pacientes}
        id = 1
        while id in ids:
            id += 1
        return id

    def buscar_por_id(self, paciente_id, incluir_inativos=True):
        try:
            id = validar_inteiro(paciente_id)
        except ValueError:
            return None
        return next((p for p in self.pacientes if p.id == id and (incluir_inativos or p.status == STATUS_ATIVO)), None)

    def buscar_por_cpf(self, cpf, incluir_inativos=True):
        try:
            cpf = validar_cpf(cpf)
        except ValueError:
            return None
        return next((p for p in self.pacientes if p.cpf == cpf and (incluir_inativos or p.status == STATUS_ATIVO)), None)

    def buscar(self, identificador, incluir_inativos=True):
        texto = str(identificador).strip()
        if texto.upper().startswith("ID:"):
            return self.buscar_por_id(texto[3:].strip(), incluir_inativos)
        if texto.upper().startswith("CPF:"):
            return self.buscar_por_cpf(texto[4:].strip(), incluir_inativos)
        if re.fullmatch(r"[0-9]{11}", texto):
            return self.buscar_por_cpf(texto, incluir_inativos)
        if re.fullmatch(r"[0-9]+", texto):
            return self.buscar_por_id(texto, incluir_inativos)
        return self.buscar_por_cpf(texto, incluir_inativos)

    def verificar_paciente_cadastrado(self, cpf, incluir_inativos=True):
        return self.buscar_por_cpf(validar_cpf(cpf), incluir_inativos) is not None

    def cadastrar_paciente(self, dados=None, **kwargs):
        dados = dados or {}
        dados = {**dados, **kwargs}
        if not isinstance(dados, dict):
            return {"sucesso": False, "mensagem": "Os dados devem ser informados em um dicionário."}
        desconhecidos = set(dados) - CAMPOS_CADASTRO
        if desconhecidos:
            return {"sucesso": False, "mensagem": f"Campo desconhecido: {next(iter(desconhecidos))}"}
        try:
            dados = {
                "nome": validar_texto(dados.get("nome"), "Nome completo"),
                "cpf": validar_cpf(dados.get("cpf")),
                "data_nascimento": validar_data(dados.get("data_nascimento")),
                "telefone": validar_telefone(dados.get("telefone")),
                "endereco": validar_texto(dados.get("endereco"), "Endereço"),
                "tipo_sanguineo": validar_tipo_sanguineo(dados.get("tipo_sanguineo")),
            }
            if self.verificar_paciente_cadastrado(dados["cpf"]):
                return {"sucesso": False, "mensagem": f"O CPF {dados['cpf']} já está cadastrado."}
            paciente_temporario = Paciente(1, **dados)
            paciente_id = self.repositorio.salvar(paciente_temporario.to_record(), "CADASTRO")
            paciente = Paciente(paciente_id, **dados)
            self.pacientes.append(paciente)
            return {"sucesso": True, "mensagem": "Paciente cadastrado com sucesso.", "paciente": paciente.to_dict()}
        except (ValueError, sqlite3.IntegrityError) as erro:
            mensagem = "O CPF informado já está cadastrado." if isinstance(erro, sqlite3.IntegrityError) else str(erro)
            return {"sucesso": False, "mensagem": mensagem}

    def consultar_paciente(self, identificador, incluir_inativos=True):
        paciente = self.buscar(identificador, incluir_inativos)
        return paciente.to_dict() if paciente else None

    def listar_pacientes(self, incluir_inativos=False):
        return [p.to_dict() for p in self.pacientes if incluir_inativos or p.status == STATUS_ATIVO]

    def listar_pacientes_inativos(self):
        return [p.to_dict() for p in self.pacientes if p.status == STATUS_INATIVO]

    def atualizar_paciente(self, paciente_id, novos_dados=None, **kwargs):
        paciente = self.buscar_por_id(paciente_id)
        if paciente is None:
            return {"sucesso": False, "mensagem": "Paciente não encontrado."}
        dados = {**(novos_dados or {}), **kwargs}
        if not dados:
            return {"sucesso": False, "mensagem": "Nenhuma alteração foi informada."}
        desconhecidos = set(dados) - CAMPOS_ATUALIZACAO
        if desconhecidos:
            return {"sucesso": False, "mensagem": f"Campo desconhecido: {next(iter(desconhecidos))}"}
        validadores = {"nome": lambda v: validar_texto(v, "Nome completo"), "cpf": validar_cpf,
        "data_nascimento": validar_data, "telefone": validar_telefone,
        "endereco": lambda v: validar_texto(v, "Endereço"),
        "tipo_sanguineo": validar_tipo_sanguineo, "status": validar_status}
        try:
            alteracoes = {campo: validadores[campo](valor) for campo, valor in dados.items()}
            novo_cpf = alteracoes.get("cpf", paciente.cpf)
            if novo_cpf != paciente.cpf and self.buscar_por_cpf(novo_cpf, True):
                return {"sucesso": False, "mensagem": f"O CPF {novo_cpf} já está cadastrado."}
            novo_telefone = alteracoes.get("telefone", paciente.telefone)
            anteriores = {campo: getattr(paciente, campo) for campo in alteracoes}
            status_anterior = paciente.status
            for campo, valor in alteracoes.items():
                setattr(paciente, campo, valor)
            try:
                operacao = "INATIVACAO" if status_anterior == STATUS_ATIVO and paciente.status == STATUS_INATIVO else "ATUALIZACAO"
                self.repositorio.salvar(paciente.to_record(), operacao)
            except Exception:
                for campo, valor in anteriores.items():
                    setattr(paciente, campo, valor)
                raise
            return {"sucesso": True, "mensagem": "Paciente atualizado com sucesso.", "paciente": paciente.to_dict()}
        except (ValueError, sqlite3.IntegrityError) as erro:
            mensagem = "O CPF informado já está cadastrado." if isinstance(erro, sqlite3.IntegrityError) else str(erro)
            return {"sucesso": False, "mensagem": mensagem}

    def desativar_paciente(self, paciente_id):
        paciente = self.buscar_por_id(paciente_id)
        if paciente is None:
            return {"sucesso": False, "mensagem": "Paciente não encontrado."}
        if paciente.status == STATUS_INATIVO:
            return {"sucesso": False, "mensagem": "O paciente já está inativo."}
        paciente.status = STATUS_INATIVO
        try:
            self.repositorio.salvar(paciente.to_record(), "INATIVACAO")
        except Exception:
            paciente.status = STATUS_ATIVO
            raise
        return {"sucesso": True, "mensagem": "Paciente desativado com sucesso.", "paciente": paciente.to_dict()}

    def excluir_paciente_inativo(self, paciente_id):
        paciente = self.buscar_por_id(paciente_id)
        if paciente is None:
            return {"sucesso": False, "mensagem": "Paciente não encontrado."}
        if paciente.status != STATUS_INATIVO:
            return {"sucesso": False, "mensagem": "Somente pacientes inativos podem ser excluídos."}
        dados = paciente.to_dict()
        self.repositorio.excluir(paciente.id)
        self.pacientes.remove(paciente)
        return {"sucesso": True, "mensagem": "Paciente excluído permanentemente.", "paciente": dados}

# Bloco: coordenação das regras de negócio, busca e operações CRUD.
