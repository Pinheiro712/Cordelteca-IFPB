import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

bd = os.path.join(BASE_DIR, "back", "database", "cordelteca.db")
pdfs = os.path.join(BASE_DIR, "back", "database", "Cordeis digitais")

conexao = sqlite3.connect(bd)
cursor = conexao.cursor()

for arquivo in os.listdir(pdfs):
    titulo = os.path.splitext(arquivo)[0]

    cursor.execute(
        "SELECT id FROM cordeis WHERE arquivo_pdf = ?", (arquivo,)
    )
    existe = cursor.fetchone()

    if existe:
        print(f"{arquivo} ja foi cadastrado")
        continue

    cursor.execute("""
        INSERT INTO cordeis
        (titulo, autor, ano, resumo, arquivo_pdf)
        VALUES (?, ?, ?, ?, ?)
    """, (
        titulo,
        None,
        None,
        None,
        arquivo
    ))

    print(f"Cadastrado: {arquivo}")

conexao.commit()
conexao.close()

print("Importação concluída!")