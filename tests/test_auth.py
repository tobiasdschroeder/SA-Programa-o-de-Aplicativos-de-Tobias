"""Testes da autenticação Flask.

Valida redirecionamentos, sessão, login, logout, CSRF e primeiro cadastro.
"""

import unittest
from app import create_app


# Repositório falso usado pelos testes para não depender de dados reais.
class RepositorioUsuarioTeste:
    def verificar_senha(self, usuario, senha):
        if usuario == "teste" and senha == "senha-correta":
            return {"id": 1, "nome": "Usuário Teste", "usuario": "teste"}
        return None

    def contar_usuarios(self):
        return 1

    def buscar_por_id(self, usuario_id):
        if usuario_id == 1:
            return {"id": 1, "nome": "Usuário Teste", "usuario": "teste", "ativo": 1}
        return None

    def criar_usuario(self, nome, usuario, senha):
        return 2

    def atualizar_usuario(self, usuario_id, nome, usuario, senha=None):
        return None

    def excluir_usuario(self, usuario_id):
        return None


class RepositorioSemUsuariosTeste:
    def contar_usuarios(self):
        return 0


# Bloco: objetos fictícios substituem o banco real durante os testes web.
class WebAuthTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "USUARIO_REPOSITORY": RepositorioUsuarioTeste(),
        })
        self.client = self.app.test_client()

    def obter_token(self):
        with self.client.session_transaction() as sessao:
            return sessao.get("csrf_token")

    def test_sem_login_redireciona_para_login(self):
        resposta = self.client.get("/dashboard")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

    def test_login_valido_abre_dashboard(self):
        self.client.get("/login")
        resposta = self.client.post("/login", data={
            "usuario": "teste",
            "senha": "senha-correta",
            "csrf_token": self.obter_token(),
        })
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/dashboard", resposta.headers["Location"])

    def test_senha_incorreta_rejeita_acesso(self):
        self.client.get("/login")
        resposta = self.client.post("/login", data={
            "usuario": "teste",
            "senha": "incorreta",
            "csrf_token": self.obter_token(),
        })
        self.assertEqual(resposta.status_code, 401)

    def test_usuario_inexistente_rejeita_acesso(self):
        self.client.get("/login")
        resposta = self.client.post("/login", data={
            "usuario": "inexistente",
            "senha": "qualquer",
            "csrf_token": self.obter_token(),
        })
        self.assertEqual(resposta.status_code, 401)

    def test_campos_vazios_rejeitados(self):
        self.client.get("/login")
        resposta = self.client.post("/login", data={
            "usuario": "",
            "senha": "",
            "csrf_token": self.obter_token(),
        })
        self.assertEqual(resposta.status_code, 400)

    def test_logout_encerra_sessao(self):
        self.client.get("/login")
        self.client.post("/login", data={
            "usuario": "teste",
            "senha": "senha-correta",
            "csrf_token": self.obter_token(),
        })
        token = self.obter_token()
        resposta = self.client.post("/logout", data={"csrf_token": token})
        self.assertEqual(resposta.status_code, 302)
        resposta = self.client.get("/dashboard")
        self.assertIn("/login", resposta.headers["Location"])

    def test_pacientes_exigem_login_e_acceptam_sessao_valida(self):
        resposta = self.client.get("/pacientes/cadastrar")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

        self.client.get("/login")
        token = self.obter_token()
        self.client.post("/login", data={
            "usuario": "teste",
            "senha": "senha-correta",
            "csrf_token": token,
        })
        resposta = self.client.get("/pacientes/cadastrar")
        self.assertEqual(resposta.status_code, 200)

    def test_csrf_invalido(self):
        resposta = self.client.post("/login", data={
            "usuario": "teste",
            "senha": "senha-correta",
            "csrf_token": "token-invalido",
        })
        self.assertEqual(resposta.status_code, 400)

    def test_primeiro_acesso_redireciona_para_cadastro(self):
        app = create_app({
            "TESTING": True,
            "USUARIO_REPOSITORY": RepositorioSemUsuariosTeste(),
        })
        client = app.test_client()
        resposta_raiz = client.get("/")
        resposta_login = client.get("/login")
        self.assertIn("/usuarios/cadastrar", resposta_raiz.headers["Location"])
        self.assertEqual(resposta_login.status_code, 200)
        self.assertIn("Cadastrar-se", resposta_login.get_data(as_text=True))

    def test_login_mostra_cadastrar_se_com_conta_existente(self):
        resposta = self.client.get("/login")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Cadastrar-se", resposta.get_data(as_text=True))

    def test_visitante_pode_cadastrar_com_conta_existente(self):
        resposta = self.client.get("/usuarios/cadastrar")
        self.assertEqual(resposta.status_code, 200)

        resposta = self.client.post("/usuarios/cadastrar", data={
            "nome": "Novo Usuário",
            "usuario": "novo.usuario",
            "senha": "senha-segura",
            "confirmar_senha": "senha-segura",
            "csrf_token": self.obter_token(),
        })
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.headers["Location"])

    def test_perfil_exige_login_e_mostra_dados(self):
        resposta = self.client.get("/perfil")
        self.assertIn("/login", resposta.headers["Location"])
        self.client.get("/login")
        token = self.obter_token()
        self.client.post("/login", data={
            "usuario": "teste",
            "senha": "senha-correta",
            "csrf_token": token,
        })
        resposta = self.client.get("/perfil")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("Meu perfil", resposta.get_data(as_text=True))

    def test_dashboard_mostra_menu_do_perfil(self):
        self.client.get("/login")
        token = self.obter_token()
        resposta = self.client.post("/login", data={
            "usuario": "teste",
            "senha": "senha-correta",
            "csrf_token": token,
        })
        self.assertEqual(resposta.status_code, 302)
        resposta = self.client.get("/dashboard")
        conteudo = resposta.get_data(as_text=True)
        self.assertIn("profile-menu", conteudo)
        self.assertIn("Meu perfil", conteudo)


if __name__ == "__main__":
    unittest.main()
