import json
from collections import Counter
from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/")
def inicio():
    return render_template("index.html")

@app.route("/gerar", methods=["POST"])
def gerar_wrapped():
    arquivos = request.files.getlist("arquivo_json")
    todas_reproducoes = []

    for arquivo in arquivos:
        if arquivo.filename != "":
            conteudo = json.load(arquivo)
            todas_reproducoes.extend(conteudo)

    # Dicionários especiais (Counter) que começam em 0 e facilitam somas
    tempo_por_artista = Counter()
    tempo_por_musica = Counter()
    contagem_por_musica = Counter()
    tempo_total_ms = 0

    for item in todas_reproducoes:
        # Compatível tanto com o JSON padrão quanto com o histórico estendido
        artista = item.get("artistName") or item.get("master_metadata_album_artist_name")
        musica = item.get("trackName") or item.get("master_metadata_track_name")
        ms = item.get("msPlayed") or item.get("ms_played") or 0

        # Ignora podcasts/entradas sem artista ou reproduções muito curtas (< 30 segundos)
        if not artista or not musica or ms < 30000:
            continue

        tempo_total_ms += ms
        tempo_por_artista[artista] += ms
        
        # Guarda a dupla (musica, artista) para não misturar músicas de mesmo nome
        chave_musica = (musica, artista)
        tempo_por_musica[chave_musica] += ms
        contagem_por_musica[chave_musica] += 1

    # Converte milissegundos totais em minutos e horas inteiras
    total_minutos = round(tempo_total_ms / 60000)
    total_horas = round(total_minutos / 60, 1)

    # Pega os 5 primeiros artistas e converte o tempo de cada um para minutos
    top_artistas = [
        {"nome": artista, "minutos": round(ms / 60000)}
        for artista, ms in tempo_por_artista.most_common(5)
    ]

    # Pega as 5 músicas mais ouvidas por tempo e inclui quantas vezes foram tocadas
    top_musicas = [
        {
            "titulo": musica,
            "artista": artista,
            "minutos": round(ms / 60000),
            "plays": contagem_por_musica[(musica, artista)]
        }
        for (musica, artista), ms in tempo_por_musica.most_common(5)
    ]

    return render_template(
        "wrapped.html",
        total_minutos=total_minutos,
        total_horas=total_horas,
        total_artistas=len(tempo_por_artista),
        top_artistas=top_artistas,
        top_musicas=top_musicas
    )

if __name__ == "__main__":
    app.run(debug=True)