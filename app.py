from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os

from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

app = Flask(__name__)


# ==========================
# CONFIGURAÇÕES
# ==========================

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///alunos.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


UPLOAD_FOLDER = "static/fotos/alunos"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


db = SQLAlchemy(app)



# ==========================
# BANCO DE DADOS
# ==========================


class Aluno(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nome = db.Column(
        db.String(100),
        nullable=False
    )


    data_nascimento = db.Column(
        db.String(20),
        nullable=False
    )


    telefone = db.Column(
        db.String(20),
        nullable=False
    )


    turma = db.Column(
        db.String(50),
        nullable=False
    )


    observacoes = db.Column(
        db.Text
    )


    foto = db.Column(
        db.String(200)
    )





# ==========================
# INÍCIO
# ==========================


@app.route("/")
def inicio():

    total_alunos = Aluno.query.count()


    alunos = Aluno.query.all()


    turmas = len(
        set(
            aluno.turma 
            for aluno in alunos
        )
    )


    ultimos_alunos = Aluno.query.order_by(
        Aluno.id.desc()
    ).limit(5).all()



    return render_template(
        "index.html",
        total_alunos=total_alunos,
        total_turmas=turmas,
        ultimos_alunos=ultimos_alunos
    )





# ==========================
# CADASTRO
# ==========================


@app.route("/cadastrar", methods=["GET","POST"])
def cadastrar():


    if request.method == "POST":


        foto = request.files.get("foto")


        nome_foto = None



        if foto and foto.filename != "":


            nome_foto = secure_filename(
                foto.filename
            )


            caminho = os.path.join(
                app.config["UPLOAD_FOLDER"],
                nome_foto
            )


            foto.save(caminho)




        novo_aluno = Aluno(

            nome=request.form["nome"],

            data_nascimento=request.form["data_nascimento"],

            telefone=request.form["telefone"],

            turma=request.form["turma"],

            observacoes=request.form["observacoes"],

            foto=nome_foto

        )



        db.session.add(novo_aluno)

        db.session.commit()



        return redirect("/alunos")



    return render_template(
        "cadastro.html"
    )






# ==========================
# LISTA DE ALUNOS
# ==========================


@app.route("/alunos")
def alunos():


    lista_alunos = Aluno.query.all()



    return render_template(
        "alunos.html",
        alunos=lista_alunos
    )






# ==========================
# PERFIL DO ATLETA
# ==========================


@app.route("/perfil/<int:id>")
def perfil(id):


    aluno = Aluno.query.get_or_404(id)



    return render_template(
        "perfil.html",
        aluno=aluno
    )






# ==========================
# EDITAR
# ==========================


@app.route("/editar/<int:id>", methods=["GET","POST"])
def editar(id):


    aluno = Aluno.query.get_or_404(id)



    if request.method == "POST":


        aluno.nome = request.form["nome"]

        aluno.data_nascimento = request.form["data_nascimento"]

        aluno.telefone = request.form["telefone"]

        aluno.turma = request.form["turma"]

        aluno.observacoes = request.form["observacoes"]



        db.session.commit()



        return redirect("/alunos")




    return render_template(
        "editar.html",
        aluno=aluno
    )







# ==========================
# EXCLUIR
# ==========================


@app.route("/excluir/<int:id>")
def excluir(id):


    aluno = Aluno.query.get_or_404(id)



    db.session.delete(aluno)


    db.session.commit()



    return redirect("/alunos")







# ==========================
# CRIAR BANCO
# ==========================


with app.app_context():

    db.create_all()



# ==========================
# INICIAR
# ==========================


if __name__ == "__main__":


    os.makedirs(
        UPLOAD_FOLDER,
        exist_ok=True
    )


    app.run(
        debug=True
    )

