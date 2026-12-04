"""Testes das operações web de pacientes usando dados totalmente fictícios."""

import tempfile
import unittest
from pathlib import Path

from app import create_app
from models.paciente import PacienteManager, SQLitePacienteRepository


# Bloco: banco temporário e repositórios fictícios evitam alterações reais.
class RepositorioUsuarioTeste:
    """Repositório mínimo que permite autenticar uma conta fictícia nos testes."""

    def contar_usuarios(self):
        return 1

    def verificar_senha(self, usuario, senha):
        if usuario == "ficticio" and senha == "senha-ficticia":
            return {"id": 1, "nome": "Usuário Fictício", "usuario": "ficticio"}
        return None


class OperacoesPacienteWebTests(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory()
        banco = Path(self.diretorio.name) / "pacientes.sqlite3"
        manager = PacienteManager(SQLitePacienteRepository(banco))
        self.app = create_app({
            "TESTING": True,
            "USUARIO_REPOSITORY": RepositorioUsuarioTeste(),
            "PACIENTE_MANAGER": manager,
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.diretorio.cleanup()

    def autenticar(self):
        self.client.get("/login")
        with self.client.session_transaction() as sessao:
            token = sessao.get("csrf_token")
        return self.client.post("/login", data={
            "usuario": "ficticio",
            "senha": "senha-ficticia",
            "csrf_token": token,
        })

    def token_csrf(self):
        with self.client.session_transaction() as sessao:
            return sessao.get("csrf_token")

    def dados_paciente(self, cpf="11111111111"):
        return {
            "nome": "Paciente Demonstracao",
            "cpf": cpf,
            "data_nascimento": "10/05/1990",
            "telefone": "(11) 91234-5678",
            "endereco": "Rua Fictícia, 100",
            "tipo_sanguineo": "O+",
            "csrf_token": self.token_csrf(),
        }

    def test_login_dados_ficticios_cadastro_duplicado_e_verificacao(self):
        self.assertEqual(self.autenticar().status_code, 302)

        cadastro = self.client.post("/pacientes/cadastrar", data=self.dados_paciente())
        self.assertEqual(cadastro.status_code, 200)

        duplicado = self.client.post("/pacientes/cadastrar", data=self.dados_paciente())
        conteudo = duplicado.get_data(as_text=True)
        self.assertIn("já está cadastrado", conteudo)

        verificacao = self.client.post("/pacientes/verificar", data={
            "cpf": "11111111111",
            "csrf_token": self.token_csrf(),
        })
        self.assertEqual(verificacao.status_code, 200)
        self.assertIn("já cadastrado", verificacao.get_data(as_text=True))

    def test_csrf_invalido_em_operacao_de_paciente(self):
        self.autenticar()
        resposta = self.client.post("/pacientes/cadastrar", data={
            **self.dados_paciente(),
            "csrf_token": "token-invalido",
        })
        self.assertEqual(resposta.status_code, 400)

    def test_edicao_exibe_iso_e_persiste_endereco_tipo_sanguineo(self):
        self.assertEqual(self.autenticar().status_code, 302)
        cadastro = self.client.post("/pacientes/cadastrar", data=self.dados_paciente())
        self.assertEqual(cadastro.status_code, 200)

        consulta = self.app.config["PACIENTE_MANAGER"].consultar_paciente("11111111111")
        paciente_id = consulta["id"]

        edicao = self.client.get(f"/pacientes/atualizar?paciente_id={paciente_id}")
        html = edicao.get_data(as_text=True)
        self.assertIn('name="data_nascimento" type="date" value="1990-05-10"', html)
        self.assertIn('name="endereco"', html)
        self.assertIn('name="tipo_sanguineo"', html)

        resposta = self.client.post("/pacientes/atualizar", data={
            "paciente_id": str(paciente_id),
            "endereco": "Rua Atualizada, 200",
            "tipo_sanguineo": "AB+",
            "data_nascimento": "1991-06-11",
            "csrf_token": self.token_csrf(),
        })
        self.assertEqual(resposta.status_code, 200)

        atualizado = self.app.config["PACIENTE_MANAGER"].consultar_paciente(paciente_id)
        self.assertEqual(atualizado["endereco"], "Rua Atualizada, 200")
        self.assertEqual(atualizado["tipo_sanguineo"], "AB+")
        self.assertEqual(atualizado["data_nascimento_iso"], "1991-06-11")


if __name__ == "__main__":
    unittest.main()
