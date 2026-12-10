import json
from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/")
def inicio():
    return render_template("index.html")

@app.route("/gerar", methods=["POST"])
def gerar_wrapped():
    # Pega a lista de arquivos enviados pelo campo 'arquivo_json'
    arquivos = request.files.getlist("arquivo_json")
    
    todas_reproducoes = []

    for arquivo in arquivos:
        if arquivo.filename != "":
            # Lê o conteúdo do arquivo enviado e converte de JSON para lista Python
            conteudo = json.load(arquivo)
            todas_reproducoes.extend(conteudo)

    total = len(todas_reproducoes)
    primeiro_item = todas_reproducoes[0] if total > 0 else "Nenhum dado encontrado"

    return f"<h1>Sucesso!</h1><p>Total de músicas lidas: {total}</p><pre>{primeiro_item}</pre>"

if __name__ == "__main__":
    app.run(debug=True)