from flask import Flask, render_template, request, send_from_directory, abort
import unicodedata
import sqlite3
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "back", "database", "cordelteca.db")
PDF_DIR = os.path.join(BASE_DIR, "back", "database", "Cordeis digitais")


def conectar():
    """Abre conexão com o banco e retorna linhas como dicionários."""
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def buscar_cordeis(termo="", campo="todos"):
    """Busca os cordéis no banco, filtrando pelo termo e campo escolhido."""
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM cordeis")
    todos_cordeis = [dict(row) for row in cursor.fetchall()]
    conexao.close()

    if not termo:
        return sorted(todos_cordeis, key=lambda x: x['titulo'])

    termo = normalizar(termo.strip())
    resultados = []

    for cordel in todos_cordeis:
        titulo = normalizar(cordel["titulo"] or "")
        autor = normalizar(cordel["autor"] or "")
        ano = str(cordel["ano"] or "")

        if campo == "titulo" and termo in titulo:
            resultados.append(cordel)
        elif campo == "autor" and termo in autor:
            resultados.append(cordel)
        elif campo == "ano" and termo in ano:
            resultados.append(cordel)
        elif campo == "todos" and (termo in titulo or termo in autor or termo in ano):
            resultados.append(cordel)

    return sorted(resultados, key=lambda x: x['titulo'])


def buscar_cordel_por_id(cordel_id):
    """Busca um único cordel pelo id. Retorna None se não existir."""
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM cordeis WHERE id = ?", (cordel_id,))
    linha = cursor.fetchone()
    conexao.close()
    return dict(linha) if linha else None


def normalizar(texto):
    """Remove acentos e coloca em minúsculas, para facilitar a busca
    (ex: 'lampiao' encontra 'Lampião')."""
    texto = unicodedata.normalize('NFKD', texto)
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


@app.route('/')
def index():
    termo = request.args.get('termo', '')
    campo = request.args.get('campo', 'todos')
    cordeis = buscar_cordeis(termo, campo)
    return render_template('index.html', cordeis=cordeis, termo=termo, campo=campo)


@app.route('/cordel/<int:cordel_id>')
def detalhe(cordel_id):
    cordel = buscar_cordel_por_id(cordel_id)
    if cordel is None:
        abort(404)
    return render_template('cordel.html', cordel=cordel)


@app.route('/download/<int:cordel_id>')
def download(cordel_id):
    cordel = buscar_cordel_por_id(cordel_id)
    if cordel is None:
        abort(404)
    return send_from_directory(
        PDF_DIR,
        cordel['arquivo_pdf'],
        as_attachment=True
    )


if __name__ == '__main__':
    app.run(debug=True)