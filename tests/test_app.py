"""Testes automáticos. Rode com:  python -m unittest discover tests"""

import io
import os
import sys
import tempfile
import unittest

PASTA_TEMP = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(PASTA_TEMP, "teste.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import Aluno, Usuario, app, db  # noqa: E402

DADOS = {
    "nome": "João D'Ávila",
    "data_nascimento": "2010-05-20",
    "telefone": "(44) 99999-0000",
    "turma": "Tarde",
    "posicao": "Goleiro",
    "categoria": "Sub-15",
    "data_entrada": "2024-02-01",
    "observacoes": "Teste",
}


class TesteApp(unittest.TestCase):
    def setUp(self):
        app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=False,
            UPLOAD_FOLDER=os.path.join(PASTA_TEMP, "fotos"),
        )
        with app.app_context():
            db.drop_all()
            db.create_all()
            admin = Usuario(usuario="admin")
            admin.definir_senha("senha123")
            db.session.add(admin)
            db.session.commit()
        self.cliente = app.test_client()

    def entrar(self):
        return self.cliente.post("/login", data={"usuario": "admin", "senha": "senha123"})

    def test_paginas_exigem_login(self):
        for url in ("/", "/alunos", "/cadastrar"):
            resposta = self.cliente.get(url)
            self.assertEqual(resposta.status_code, 302)
            self.assertIn("/login", resposta.location)

    def test_login_com_senha_errada(self):
        resposta = self.cliente.post("/login", data={"usuario": "admin", "senha": "x"})
        self.assertIn("inválidos".encode(), resposta.data)

    def test_cadastrar_salva_todos_os_campos(self):
        self.entrar()
        self.cliente.post("/cadastrar", data=DADOS)
        with app.app_context():
            aluno = db.session.scalars(db.select(Aluno)).one()
            for campo, valor in DADOS.items():
                self.assertEqual(getattr(aluno, campo), valor, campo)

    def test_cadastrar_sem_campo_obrigatorio(self):
        self.entrar()
        resposta = self.cliente.post("/cadastrar", data={**DADOS, "nome": ""})
        self.assertEqual(resposta.status_code, 400)
        with app.app_context():
            self.assertEqual(db.session.scalar(db.select(db.func.count(Aluno.id))), 0)

    def test_foto_recebe_nome_unico_e_e_apagada_ao_excluir(self):
        self.entrar()
        for _ in range(2):
            self.cliente.post(
                "/cadastrar",
                data={**DADOS, "foto": (io.BytesIO(b"img"), "foto.png")},
                content_type="multipart/form-data",
            )
        with app.app_context():
            alunos = db.session.scalars(db.select(Aluno)).all()
            fotos = {a.foto for a in alunos}
            self.assertEqual(len(fotos), 2)
            primeiro = alunos[0]
            caminho = os.path.join(app.config["UPLOAD_FOLDER"], primeiro.foto)
            self.assertTrue(os.path.isfile(caminho))
        self.cliente.post(f"/excluir/{primeiro.id}")
        self.assertFalse(os.path.isfile(caminho))

    def test_foto_com_extensao_invalida(self):
        self.entrar()
        resposta = self.cliente.post(
            "/cadastrar",
            data={**DADOS, "foto": (io.BytesIO(b"x"), "virus.exe")},
            content_type="multipart/form-data",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_excluir_nao_aceita_get(self):
        self.entrar()
        self.cliente.post("/cadastrar", data=DADOS)
        self.assertEqual(self.cliente.get("/excluir/1").status_code, 405)

    def test_editar(self):
        self.entrar()
        self.cliente.post("/cadastrar", data=DADOS)
        self.cliente.post("/editar/1", data={**DADOS, "posicao": "Atacante"})
        with app.app_context():
            self.assertEqual(db.session.get(Aluno, 1).posicao, "Atacante")

    def test_busca_e_paginas_renderizam(self):
        self.entrar()
        self.cliente.post("/cadastrar", data=DADOS)
        for url in ("/", "/alunos", "/alunos?busca=jo&turma=Tarde", "/perfil/1", "/editar/1"):
            self.assertEqual(self.cliente.get(url).status_code, 200, url)
        self.assertIn("20/05/2010".encode(), self.cliente.get("/perfil/1").data)


if __name__ == "__main__":
    unittest.main()
