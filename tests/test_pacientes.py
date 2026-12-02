"""Testes de regras de negócio e persistência usando somente dados fictícios.

Cada teste usa um banco temporário para não alterar dados reais.
"""

import tempfile
import unittest
from pathlib import Path

from models.paciente import PacienteManager, SQLitePacienteRepository


# Bloco: configuração isolada usada por todos os testes desta classe.
class PacienteManagerTests(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        caminho_banco = Path(self.diretorio.name) / "teste.sqlite3"
        self.repositorio = SQLitePacienteRepository(caminho_banco)
        self.manager = PacienteManager(self.repositorio)
        self.dados = {
            "nome": "Pessoa Fictícia",
            "cpf": "529.982.247-25",
            "data_nascimento": "10/05/1990",
            "telefone": "(11) 91234-5678",
            "endereco": "Rua de Teste, 10",
            "tipo_sanguineo": "O+",
        }

    def tearDown(self):
        self.diretorio.cleanup()

    def cadastrar(self):
        return self.manager.cadastrar_paciente(self.dados)

    def test_cadastro_valido_e_cpf_repetido(self):
        self.assertTrue(self.cadastrar()["sucesso"])
        repetido = self.manager.cadastrar_paciente(self.dados)
        self.assertFalse(repetido["sucesso"])
        self.assertIn("já está cadastrado", repetido["mensagem"])

    def test_rejeita_cpf_invalido_e_data_futura(self):
        cpf_ficticio = dict(self.dados, cpf="11111111111")
        cpf_formato_invalido = dict(self.dados, cpf="CPF-123")
        data_futura = dict(self.dados, cpf="11144477735", data_nascimento="31/12/2999")
        self.assertTrue(self.manager.cadastrar_paciente(cpf_ficticio)["sucesso"])
        self.assertFalse(self.manager.cadastrar_paciente(cpf_formato_invalido)["sucesso"])
        resultado_futuro = self.manager.cadastrar_paciente(data_futura)
        self.assertFalse(resultado_futuro["sucesso"])
        self.assertIn("não pode ser futura", resultado_futuro["mensagem"])

    def test_telefone_valido_e_invalido(self):
        self.assertTrue(self.cadastrar()["sucesso"])
        telefone_invalido = dict(self.dados, cpf="11144477735", telefone="123")
        self.assertFalse(self.manager.cadastrar_paciente(telefone_invalido)["sucesso"])

    def test_consulta_por_id_e_cpf(self):
        paciente = self.cadastrar()["paciente"]
        cpf_normalizado = self.dados["cpf"].replace(".", "").replace("-", "")
        self.assertEqual(
            self.manager.consultar_paciente(paciente["id"])["cpf"],
            cpf_normalizado,
        )
        paciente_por_cpf = self.manager.consultar_paciente(self.dados["cpf"])
        self.assertEqual(paciente_por_cpf["id"], paciente["id"])

    def test_atualizacao_invalida_nao_altera_registro(self):
        paciente = self.cadastrar()["paciente"]
        atualizacao = self.manager.atualizar_paciente(
            paciente["id"],
            {"nome": "Novo nome", "telefone": "ruim"},
        )
        self.assertFalse(atualizacao["sucesso"])
        paciente_atual = self.manager.consultar_paciente(paciente["id"])
        self.assertEqual(paciente_atual["nome"], self.dados["nome"])

    def test_atualizacao_valida_e_inativacao_sao_persistidas(self):
        paciente = self.cadastrar()["paciente"]
        atualizacao = self.manager.atualizar_paciente(
            paciente["id"], {"nome": "Nome Atualizado"}
        )
        self.assertTrue(atualizacao["sucesso"])
        manager_reinizado = PacienteManager(self.repositorio)
        nome_persistido = manager_reinizado.consultar_paciente(paciente["id"])["nome"]
        self.assertEqual(nome_persistido, "Nome Atualizado")
        inativacao = self.manager.atualizar_paciente(
            paciente["id"], {"status": "inativo"}
        )
        self.assertTrue(inativacao["sucesso"])
        operacoes = [item["operacao"] for item in self.repositorio.listar_transacoes()]
        self.assertEqual(operacoes, ["CADASTRO", "ATUALIZACAO", "INATIVACAO"])

    def test_persistencia_ciclo_de_vida_e_trilha(self):
        paciente = self.cadastrar()["paciente"]
        manager_reinizado = PacienteManager(self.repositorio)
        self.assertIsNotNone(manager_reinizado.consultar_paciente(paciente["id"]))
        exclusao_ativa = manager_reinizado.excluir_paciente_inativo(paciente["id"])
        self.assertFalse(exclusao_ativa["sucesso"])
        desativacao = manager_reinizado.desativar_paciente(paciente["id"])
        self.assertTrue(desativacao["sucesso"])
        self.assertEqual(manager_reinizado.listar_pacientes(), [])
        self.assertEqual(len(manager_reinizado.listar_pacientes_inativos()), 1)
        exclusao_inativa = manager_reinizado.excluir_paciente_inativo(paciente["id"])
        self.assertTrue(exclusao_inativa["sucesso"])
        manager_final = PacienteManager(self.repositorio)
        self.assertIsNone(manager_final.consultar_paciente(paciente["id"]))
        operacoes = [item["operacao"] for item in self.repositorio.listar_transacoes()]
        self.assertEqual(operacoes, ["CADASTRO", "INATIVACAO", "EXCLUSAO"])

    def test_autoincrement_e_persistencia_apos_reinicio(self):
        primeiro = self.cadastrar()["paciente"]
        segundo = self.manager.cadastrar_paciente(
            dict(self.dados, cpf="11144477735", telefone="11987654321")
        )["paciente"]
        terceiro = self.manager.cadastrar_paciente(
            dict(self.dados, cpf="12345678909", telefone="11976543210")
        )["paciente"]
        self.assertEqual(
            [primeiro["id"], segundo["id"], terceiro["id"]],
            [1, 2, 3],
        )

        self.manager.desativar_paciente(segundo["id"])
        self.manager.excluir_paciente_inativo(segundo["id"])
        manager_reinizado = PacienteManager(self.repositorio)
        resultado_id_dois = manager_reinizado.cadastrar_paciente(
            dict(self.dados, cpf="11144477735", telefone="11987654321")
        )

        self.assertTrue(resultado_id_dois["sucesso"])
        self.assertGreater(resultado_id_dois["paciente"]["id"], terceiro["id"])

        manager_reinizado.desativar_paciente(terceiro["id"])
        manager_reinizado.excluir_paciente_inativo(terceiro["id"])
        resultado_id_tres = manager_reinizado.cadastrar_paciente(
            dict(self.dados, cpf="12345678909", telefone="11976543210")
        )

        self.assertTrue(resultado_id_tres["sucesso"])
        self.assertGreater(resultado_id_tres["paciente"]["id"], resultado_id_dois["paciente"]["id"])

    def test_aceita_cpf_ficticio_e_rejeita_formato_invalido(self):
        cpf_ficticio = dict(self.dados, cpf="11111111111")
        cpf_formato_invalido = dict(self.dados, cpf="CPF-123")
        data_futura = dict(self.dados, cpf="11144477735", data_nascimento="31/12/2999")
        self.assertTrue(self.manager.cadastrar_paciente(cpf_ficticio)["sucesso"])
        self.assertFalse(self.manager.cadastrar_paciente(cpf_formato_invalido)["sucesso"])
        resultado_futuro = self.manager.cadastrar_paciente(data_futura)
        self.assertFalse(resultado_futuro["sucesso"])
        self.assertIn("não pode ser futura", resultado_futuro["mensagem"])

    def test_permite_telefone_compartilhado(self):
        self.assertTrue(self.cadastrar()["sucesso"])
        segundo = self.manager.cadastrar_paciente(dict(
            self.dados,
            cpf="11144477735",
            telefone="11912345678",
        ))
        self.assertTrue(segundo["sucesso"])

        atualizacao = self.manager.atualizar_paciente(
            segundo["paciente"]["id"],
            {"telefone": "(11) 91234-5678"},
        )
        self.assertTrue(atualizacao["sucesso"])

    def test_crud_persistente_e_operacoes_de_auditoria(self):
        cadastro = self.manager.cadastrar_paciente(self.dados)
        self.assertTrue(cadastro["sucesso"])
        paciente_id = cadastro["paciente"]["id"]

        reinizado = PacienteManager(self.repositorio)
        self.assertIsNotNone(reinizado.consultar_paciente(paciente_id))

        atualizacao = reinizado.atualizar_paciente(
            paciente_id,
            {"nome": "Paciente Atualizado", "status": "inativo"},
        )
        self.assertTrue(atualizacao["sucesso"])

        reinizado_apos_edicao = PacienteManager(self.repositorio)
        consultado = reinizado_apos_edicao.consultar_paciente(paciente_id)
        self.assertEqual(consultado["nome"], "Paciente Atualizado")

        exclusao = reinizado_apos_edicao.excluir_paciente_inativo(paciente_id)
        self.assertTrue(exclusao["sucesso"])

        reinizado_final = PacienteManager(self.repositorio)
        self.assertIsNone(reinizado_final.consultar_paciente(paciente_id))
        operacoes = [item["operacao"] for item in self.repositorio.listar_transacoes()]
        self.assertEqual(operacoes, ["CADASTRO", "INATIVACAO", "EXCLUSAO"])

    def test_rejeita_datas_inexistentes_formatos_invalidos_e_futuras(self):
        for data in ("31/02/2024", "2024-02-30", "40/12/2024", "31-12-2024"):
            resultado = self.manager.cadastrar_paciente(dict(
                self.dados,
                cpf="11144477735",
                data_nascimento=data,
            ))
            self.assertFalse(resultado["sucesso"])

        resultado = self.manager.cadastrar_paciente(dict(
            self.dados,
            cpf="11144477735",
            data_nascimento="31/12/2999",
        ))
        self.assertFalse(resultado["sucesso"])
        self.assertIn("futura", resultado["mensagem"])

    def test_migracao_antiga_remove_indice_unico_e_preserva_dados(self):
        import sqlite3

        banco_legado = Path(self.diretorio.name) / "legado.sqlite3"
        with sqlite3.connect(banco_legado) as conexao:
            conexao.executescript("""
                CREATE TABLE pacientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL, cpf TEXT NOT NULL UNIQUE,
                    data_nascimento TEXT NOT NULL, telefone TEXT NOT NULL,
                    endereco TEXT NOT NULL, tipo_sanguineo TEXT,
                    status TEXT NOT NULL CHECK (status IN ('ativo', 'inativo'))
                );
                CREATE UNIQUE INDEX uq_pacientes_telefone_ativo
                ON pacientes(telefone) WHERE status = 'ativo';
                CREATE TABLE transacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    paciente_id INTEGER,
                    operacao TEXT NOT NULL,
                    registrada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                INSERT INTO pacientes
                (nome, cpf, data_nascimento, telefone, endereco, tipo_sanguineo, status)
                VALUES ('Paciente Legado', '52998224725', '1990-05-10',
                        '11912345678', 'Rua Legada', 'O+', 'ativo');
                INSERT INTO transacoes (paciente_id, operacao)
                VALUES (1, 'CADASTRO');
            """)

        repository = SQLitePacienteRepository(banco_legado)
        manager = PacienteManager(repository)
        self.assertIsNotNone(manager.consultar_paciente(1))

        with sqlite3.connect(banco_legado) as conexao:
            indice = conexao.execute("""
                SELECT 1 FROM sqlite_master
                WHERE type = 'index' AND name = 'uq_pacientes_telefone_ativo'
            """).fetchone()
            colunas = conexao.execute("PRAGMA table_info(transacoes)").fetchall()

        self.assertIsNone(indice)
        self.assertTrue(any(coluna[1] == "paciente_id" and coluna[3] == 1 for coluna in colunas))

    def test_check_sql_rejeita_datas_inexistentes_e_formatos_nao_numericos(self):
        from database import database_connection

        casos = (
            "2024-02-30", "2023-02-29", "31/12/2024",
            "2024-AA-10", "2024-01-xx", "2024-1-10",
        )
        for data in casos:
            with self.assertRaises(Exception):
                with database_connection(caminho=self.repositorio.caminho) as conexao:
                    conexao.execute("""
                        INSERT INTO pacientes
                        (nome, cpf, data_nascimento, telefone, endereco, tipo_sanguineo, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, ("Pessoa SQL", "12345678909", data, "11976543210", "Rua SQL", "A+", "ativo"))

    def test_operacoes_inexistentes_nao_geram_auditoria(self):
        resultado_edicao = self.manager.atualizar_paciente(999, {"nome": "Inexistente"})
        resultado_exclusao = self.manager.excluir_paciente_inativo(999)
        self.assertFalse(resultado_edicao["sucesso"])
        self.assertFalse(resultado_exclusao["sucesso"])
        self.assertEqual(self.repositorio.listar_transacoes(), [])

    def test_rollback_reverte_edicao_quando_auditoria_falha(self):
        from database import database_connection

        cadastro = self.cadastrar()["paciente"]
        with database_connection(caminho=self.repositorio.caminho) as conexao:
            conexao.execute("""
                CREATE TRIGGER falha_auditoria
                BEFORE INSERT ON transacoes
                WHEN NEW.operacao = 'ATUALIZACAO'
                BEGIN
                    SELECT RAISE(ABORT, 'falha simulada de auditoria');
                END
            """)

        resultado = self.manager.atualizar_paciente(cadastro["id"], {"nome": "Não persistir"})
        self.assertFalse(resultado["sucesso"])
        reiniciado = PacienteManager(self.repositorio)
        self.assertEqual(reiniciado.consultar_paciente(cadastro["id"])["nome"], self.dados["nome"])


if __name__ == "__main__":
    unittest.main()