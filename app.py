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

    tempo_por_artista = Counter()
    tempo_por_musica = Counter()
    contagem_por_musica = Counter()
    dias_ativos = set()
    tempo_total_ms = 0
    total_plays_validos = 0

    for item in todas_reproducoes:
        artista = item.get("artistName") or item.get("master_metadata_album_artist_name")
        musica = item.get("trackName") or item.get("master_metadata_track_name")
        ms = item.get("msPlayed") or item.get("ms_played") or 0
        data = item.get("endTime") or item.get("ts") or ""

        if not artista or not musica or ms < 30000:
            continue

        tempo_total_ms += ms
        total_plays_validos += 1
        tempo_por_artista[artista] += ms

        if len(data) >= 10:
            dias_ativos.add(data[:10])

        chave_musica = (musica, artista)
        tempo_por_musica[chave_musica] += ms
        contagem_por_musica[chave_musica] += 1

    total_minutos = round(tempo_total_ms / 60000)
    total_horas = round(total_minutos / 60, 1)
    media_minutos_dia = round(total_minutos / len(dias_ativos)) if dias_ativos else 0

    top_artistas = [
        {"nome": artista, "minutos": round(ms / 60000)}
        for artista, ms in tempo_por_artista.most_common(5)
    ]

    top_musicas = [
        {
            "titulo": musica,
            "artista": artista,
            "minutos": round(tempo_por_musica[(musica, artista)] / 60000),
            "plays": plays
        }
        for (musica, artista), plays in contagem_por_musica.most_common(5)
    ]

    return render_template(
        "wrapped.html",
        total_minutos=total_minutos,
        total_horas=total_horas,
        total_artistas=len(tempo_por_artista),
        total_plays=total_plays_validos,
        media_dia=media_minutos_dia,
        top_artistas=top_artistas,
        top_musicas=top_musicas
    )

if __name__ == "__main__":
    app.run(debug=True)