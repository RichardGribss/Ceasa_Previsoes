from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import numpy as np
import urllib
import pandas as pd

app = FastAPI()

# Permite acesso do site
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/categorias")
def categorias():

    with open("dados/previsoes.json", encoding="utf8") as f:
        dados = json.load(f)

    return list(dados["categorias"].keys())

@app.get("/categoria/{categoria}")
def categoria(categoria: str):

    with open("dados/previsoes.json", encoding="utf8") as f:
        dados = json.load(f)

    return dados["categorias"][categoria]

@app.get("/produto/{categoria}/{produto}")
def produto(categoria: str, produto: str):

    with open("dados/previsoes.json", encoding="utf8") as f:
        dados = json.load(f)

    return dados["categorias"][categoria][produto]

@app.get("/categoria/{categoria}/media")
def media_categoria(categoria: str):

    with open("dados/previsoes.json", encoding="utf8") as f:
        dados = json.load(f)

    produtos = dados["categorias"][categoria]

    nomes = list(produtos.keys())

    datas = produtos[nomes[0]]["datas"]

    matriz = []

    for produto in produtos.values():
        matriz.append(produto["preco"])

    matriz = np.array(matriz)

    media = matriz.mean(axis=0)

    return {
        "datas": datas,
        "preco": media.tolist()
    }

@app.get("/categoria/{categoria}/oferta")
def oferta_categoria(categoria: str):

    with open("dados/previsoes.json", encoding="utf8") as f:
        dados = json.load(f)

    categoria = urllib.parse.unquote(categoria)

    produtos = dados["categorias"][categoria]

    primeiro = next(iter(produtos.values()))

    datas = primeiro["datas"]

    oferta = []
    oferta_score = []


    for i in range(len(datas)):

        contagem = {
            "Alta": 0,
            "Média": 0,
            "Baixa": 0
        }

        scores = []


        for produto in produtos.values():

            # Oferta categórica
            categoria_oferta = produto["oferta"][i]

            contagem[categoria_oferta] += 1


            # Oferta score
            if "oferta_score" in produto:
                scores.append(
                    produto["oferta_score"][i]
                )


        # Categoria predominante
        oferta.append(
            max(contagem, key=contagem.get)
        )


        # Média do score da categoria
        if scores:
            oferta_score.append(
                round(sum(scores) / len(scores), 2)
            )
        else:
            oferta_score.append(None)


    return {
        "datas": datas,
        "oferta": oferta,
        "oferta_score": oferta_score
    }

@app.get("/analise/dados")
def dados_analise():

    arquivo = "../ceasa_com_clima.csv"

    df = pd.read_csv(arquivo)


    colunas_x = []
    colunas_y = []


    for coluna in df.columns:

        if pd.api.types.is_numeric_dtype(df[coluna]):

            colunas_y.append(coluna)

        else:

            colunas_x.append(coluna)


    return {

        "colunas_x": colunas_x,

        "colunas_y": colunas_y,

        "dados": df.fillna("").to_dict(
            orient="records"
        )

    }