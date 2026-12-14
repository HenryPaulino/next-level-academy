"""Next Level Academy - sistema de cadastro de atletas."""

import os
import uuid
from datetime import date, datetime

import click
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import distinct, func, or_
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# ==========================
# CONFIGURAÇÕES
# ==========================

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-troque-esta-chave")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///alunos.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "static", "fotos", "alunos")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB por upload

EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "gif", "webp"}
POR_PAGINA = 12

db = SQLAlchemy(app)
csrf = CSRFProtect(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Faça login para acessar o sistema."
login_manager.login_message_category = "aviso"


# ==========================
# BANCO DE DADOS
# ==========================


class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(50), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)


class Aluno(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    data_nascimento = db.Column(db.String(20), nullable=False)  # AAAA-MM-DD
    telefone = db.Column(db.String(20), nullable=False)
    turma = db.Column(db.String(50), nullable=False)
    posicao = db.Column(db.String(50))
    categoria = db.Column(db.String(50))
    data_entrada = db.Column(db.String(20))  # AAAA-MM-DD
    observacoes = db.Column(db.Text)
    foto = db.Column(db.String(200))

    @property
    def idade(self):
        try:
            nasc = datetime.strptime(self.data_nascimento, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return None
        hoje = date.today()
        return hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))


@login_manager.user_loader
def carregar_usuario(usuario_id):
    return db.session.get(Usuario, int(usuario_id))


# ==========================
# FUNÇÕES AUXILIARES
# ==========================


@app.template_filter("data_br")
def data_br(valor):
    """Converte AAAA-MM-DD em DD/MM/AAAA para exibição."""
    if not valor:
        return "—"
    try:
        return datetime.strptime(valor, "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return valor


def extensao_permitida(nome_arquivo):
    return "." in nome_arquivo and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS


def salvar_foto(arquivo):
    """Salva a foto com nome único. Retorna o nome do arquivo ou None."""
    if not arquivo or arquivo.filename == "":
        return None
    nome_seguro = secure_filename(arquivo.filename)
    if not extensao_permitida(nome_seguro):
        raise ValueError("Formato de imagem não permitido. Use PNG, JPG, GIF ou WEBP.")
    extensao = nome_seguro.rsplit(".", 1)[1].lower()
    nome_final = f"{uuid.uuid4().hex}.{extensao}"
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    arquivo.save(os.path.join(app.config["UPLOAD_FOLDER"], nome_final))
    return nome_final


def remover_foto(nome_arquivo):
    if not nome_arquivo:
        return
    caminho = os.path.join(app.config["UPLOAD_FOLDER"], os.path.basename(nome_arquivo))
    if os.path.isfile(caminho):
        os.remove(caminho)


CAMPOS_OBRIGATORIOS = {
    "nome": "Nome",
    "data_nascimento": "Data de nascimento",
    "telefone": "Telefone",
    "turma": "Turma",
}


def ler_formulario():
    """Lê e valida os dados do formulário. Retorna (dados, erros)."""
    dados = {
        campo: request.form.get(campo, "").strip()
        for campo in (
            "nome",
            "data_nascimento",
            "telefone",
            "turma",
            "posicao",
            "categoria",
            "data_entrada",
            "observacoes",
        )
    }
    erros = [
        f"O campo “{rotulo}” é obrigatório."
        for campo, rotulo in CAMPOS_OBRIGATORIOS.items()
        if not dados[campo]
    ]
    for campo in ("posicao", "categoria", "data_entrada", "observacoes"):
        dados[campo] = dados[campo] or None
    return dados, erros


# ==========================
# LOGIN
# ==========================


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        usuario = db.session.execute(
            db.select(Usuario).filter_by(usuario=request.form.get("usuario", "").strip())
        ).scalar_one_or_none()

        if usuario and usuario.verificar_senha(request.form.get("senha", "")):
            login_user(usuario)
            destino = request.args.get("next")
            if not destino or not destino.startswith("/") or destino.startswith("//"):
                destino = url_for("inicio")
            return redirect(destino)

        flash("Usuário ou senha inválidos.", "erro")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu do sistema.", "sucesso")
    return redirect(url_for("login"))


# ==========================
# INÍCIO
# ==========================


@app.route("/")
@login_required
def inicio():
    total_alunos = db.session.scalar(db.select(func.count(Aluno.id)))
    total_turmas = db.session.scalar(db.select(func.count(distinct(Aluno.turma))))
    total_categorias = db.session.scalar(
        db.select(func.count(distinct(Aluno.categoria))).where(Aluno.categoria.is_not(None))
    )
    ultimos_alunos = db.session.scalars(
        db.select(Aluno).order_by(Aluno.id.desc()).limit(5)
    ).all()

    return render_template(
        "index.html",
        total_alunos=total_alunos,
        total_turmas=total_turmas,
        total_categorias=total_categorias,
        ultimos_alunos=ultimos_alunos,
    )


# ==========================
# CADASTRO
# ==========================


@app.route("/cadastrar", methods=["GET", "POST"])
@login_required
def cadastrar():
    if request.method == "POST":
        dados, erros = ler_formulario()
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("cadastro.html", aluno=dados), 400

        try:
            dados["foto"] = salvar_foto(request.files.get("foto"))
        except ValueError as erro:
            flash(str(erro), "erro")
            return render_template("cadastro.html", aluno=dados), 400

        aluno = Aluno(**dados)
        db.session.add(aluno)
        db.session.commit()
        flash(f"Atleta {aluno.nome} cadastrado com sucesso!", "sucesso")
        return redirect(url_for("perfil", id=aluno.id))

    return render_template("cadastro.html", aluno={})


# ==========================
# LISTA DE ALUNOS
# ==========================


@app.route("/alunos")
@login_required
def alunos():
    busca = request.args.get("busca", "").strip()
    turma = request.args.get("turma", "").strip()

    consulta = db.select(Aluno).order_by(Aluno.nome)
    if busca:
        termo = f"%{busca}%"
        consulta = consulta.where(
            or_(Aluno.nome.ilike(termo), Aluno.posicao.ilike(termo), Aluno.categoria.ilike(termo))
        )
    if turma:
        consulta = consulta.where(Aluno.turma == turma)

    pagina = db.paginate(consulta, per_page=POR_PAGINA, error_out=False)
    turmas = db.session.scalars(db.select(distinct(Aluno.turma)).order_by(Aluno.turma)).all()

    return render_template(
        "alunos.html", pagina=pagina, turmas=turmas, busca=busca, turma_atual=turma
    )


# ==========================
# PERFIL DO ATLETA
# ==========================


@app.route("/perfil/<int:id>")
@login_required
def perfil(id):
    aluno = db.get_or_404(Aluno, id)
    return render_template("perfil.html", aluno=aluno)


# ==========================
# EDITAR
# ==========================


@app.route("/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar(id):
    aluno = db.get_or_404(Aluno, id)

    if request.method == "POST":
        dados, erros = ler_formulario()
        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("editar.html", aluno=aluno), 400

        try:
            nova_foto = salvar_foto(request.files.get("foto"))
        except ValueError as erro:
            flash(str(erro), "erro")
            return render_template("editar.html", aluno=aluno), 400

        for campo, valor in dados.items():
            setattr(aluno, campo, valor)

        if nova_foto:
            remover_foto(aluno.foto)
            aluno.foto = nova_foto
        elif request.form.get("remover_foto"):
            remover_foto(aluno.foto)
            aluno.foto = None

        db.session.commit()
        flash("Alterações salvas com sucesso!", "sucesso")
        return redirect(url_for("perfil", id=aluno.id))

    return render_template("editar.html", aluno=aluno)


# ==========================
# EXCLUIR
# ==========================


@app.route("/excluir/<int:id>", methods=["POST"])
@login_required
def excluir(id):
    aluno = db.get_or_404(Aluno, id)
    nome, foto = aluno.nome, aluno.foto
    db.session.delete(aluno)
    db.session.commit()
    remover_foto(foto)
    flash(f"Atleta {nome} excluído.", "sucesso")
    return redirect(url_for("alunos"))


# ==========================
# ERROS
# ==========================


@app.errorhandler(413)
def arquivo_grande(_erro):
    flash("A imagem é muito grande (máximo 5 MB).", "erro")
    return redirect(request.referrer or url_for("inicio"))


# ==========================
# COMANDOS DE TERMINAL
# ==========================


@app.cli.command("criar-admin")
@click.argument("usuario")
@click.password_option()
def criar_admin(usuario, password):
    """Cria (ou redefine a senha de) um usuário administrador."""
    existente = db.session.execute(
        db.select(Usuario).filter_by(usuario=usuario)
    ).scalar_one_or_none()
    conta = existente or Usuario(usuario=usuario)
    conta.definir_senha(password)
    db.session.add(conta)
    db.session.commit()
    click.echo(f"Usuário '{usuario}' {'atualizado' if existente else 'criado'}.")


# ==========================
# CRIAR BANCO
# ==========================

with app.app_context():
    db.create_all()


# ==========================
# INICIAR
# ==========================

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
