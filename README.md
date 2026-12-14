# ⚽ Next Level Academy — Cadastro de Atletas

Sistema web para gestão de atletas de uma academia de futebol: cadastro, perfil, edição, busca por nome/posição/categoria e filtro por turma.

Feito com **Python + Flask + SQLite**.

O projeto foi desenvolvido pensando em uma rotina real de uma academia esportiva.

![Painel inicial](docs/screenshots/inicio.png)

## 📸 Telas

| Lista de atletas | Perfil do atleta |
|---|---|
| ![Lista de atletas](docs/screenshots/atletas.png) | ![Perfil do atleta](docs/screenshots/perfil.png) |

| Cadastro | Login | Celular |
|---|---|---|
| ![Cadastro](docs/screenshots/cadastro.png) | ![Login](docs/screenshots/login.png) | ![Versão para celular](docs/screenshots/celular.png) |

> Os dados exibidos nas imagens são fictícios.

## ✨ Funcionalidades

- Login com senha criptografada (acesso restrito à equipe)
- Cadastro de atletas com foto, turma, categoria, posição e data de entrada
- Perfil com idade calculada automaticamente
- Busca, filtro por turma e paginação
- Edição com troca ou remoção de foto
- Proteção contra CSRF e validação de uploads (tipo e tamanho)
- Layout responsivo (computador e celular)

## 🚀 Como rodar

Requisitos: Python 3.10 ou superior.

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Criar o primeiro usuário (vai pedir a senha)
flask --app app criar-admin seu_usuario

# 4. Iniciar
flask --app app run --debug
```

Acesse <http://127.0.0.1:5000>.

### Configuração

Para colocar em produção, defina as variáveis de ambiente (veja `.env.example`):

| Variável | Para que serve |
|---|---|
| `SECRET_KEY` | Chave usada para proteger sessões e formulários. **Obrigatória em produção.** |
| `DATABASE_URL` | Endereço do banco (padrão: `sqlite:///alunos.db`, salvo em `instance/`). |
| `FLASK_DEBUG` | `1` liga o modo de depuração quando rodar com `python app.py`. Nunca use em produção. |

## 🧪 Testes

```bash
python -m unittest discover tests -v
```

## 📁 Estrutura

```
app.py                 # rotas, modelos e regras do sistema
templates/
  base.html            # layout comum (menu, avisos, rodapé)
  _formulario.html     # formulário usado no cadastro e na edição
  _avatar.html         # foto ou iniciais do atleta
  index.html, alunos.html, perfil.html, cadastro.html, editar.html, login.html
static/
  style.css            # tema visual
  img/logo.png
  fotos/alunos/        # fotos enviadas (não vão para o Git)
tests/test_app.py      # testes automáticos
```

## 🔒 Privacidade (LGPD)

O sistema guarda dados pessoais de atletas, muitos deles menores de idade. Por isso:

- o banco de dados (`instance/`) e as fotos (`static/fotos/alunos/`) **não são enviados ao GitHub**;
- todas as páginas exigem login;
- faça backup do banco e das fotos em local seguro.

## 🔄 Mantendo atualizado

- Veja os pacotes desatualizados com `pip list --outdated`. Atualize, rode os testes e só então atualize o `requirements.txt` (`pip freeze > requirements.txt`, salvando o arquivo em **UTF-8**).
- O Dependabot (em `.github/dependabot.yml`) abre pedidos de atualização automaticamente no GitHub.
- Os testes rodam sozinhos a cada envio ao GitHub (GitHub Actions).

## 🧑‍💻 Desenvolvedor

**Henry Paulino**

Estudante de Análise e Desenvolvimento de Sistemas.

Focado em Python, desenvolvimento web e análise de dados.
