import joblib
import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime

# ==========================
# CONFIGURAÇÕES
# ==========================

from datetime import datetime

previsoes = {
    "ultima_atualizacao": datetime.now().strftime("%Y-%m-%d"),
    "dias_previstos": 14,
    "fonte_clima": "Open-Meteo",
    "categorias": {}
}

DIAS_PREVISAO = 14

# Coordenadas das capitais
COORDENADAS = {
    "PR": (-25.4284, -49.2733),
    "SP": (-23.5505, -46.6333),
    "SC": (-27.5949, -48.5482),
    "RS": (-30.0346, -51.2177),
    "MG": (-19.9167, -43.9345)
}

# ==========================
# CARREGA MODELOS
# ==========================

modelo_preco = joblib.load("modelos/modelo_preco.joblib")
modelo_oferta = joblib.load("modelos/modelo_oferta.joblib")

# ==========================
# BASE HISTÓRICA
# ==========================

df = pd.read_csv("ceasa_com_clima.csv")

# Último registro de cada produto
produtos = (
    df.sort_values("Data")
      .groupby("Produto")
      .last()
      .reset_index()
)

# ==========================
# FUNÇÕES
# ==========================

def temporada(mes):

    if mes in [12,1,2]:
        return "Verão"

    if mes in [3,4,5]:
        return "Outono"

    if mes in [6,7,8]:
        return "Inverno"

    return "Primavera"


def obter_clima(uf):

    lat, lon = COORDENADAS[uf]

    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}"
        f"&longitude={lon}"
        f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
        f"&forecast_days={DIAS_PREVISAO}"
        f"&timezone=America/Sao_Paulo"
    )

    resposta = requests.get(url).json()

    return resposta["daily"]


# ==========================
# GERA PREVISÕES
# ==========================

resultado = {}

cache_clima = {}

for _, produto in produtos.iterrows():

    uf = produto["Origem"]

    if uf not in cache_clima:
        cache_clima[uf] = obter_clima(uf)

    clima = cache_clima[uf]

    linhas = []

    for i in range(DIAS_PREVISAO):

        data = pd.to_datetime(clima["time"][i])

        tmax = clima["temperature_2m_max"][i]
        tmin = clima["temperature_2m_min"][i]

        linha = {

            "Ano": data.year,
            "Mes": data.month,
            "Dia": data.day,
            "DiaSemana": data.day_name(locale="pt_BR"),

            "Produto": produto["Produto"],
            "Categoria": produto["Categoria"],
            "Origem": produto["Origem"],
            "Unidade": produto["Unidade"],

            "Precipitacao_mm": clima["precipitation_sum"][i],

            "Temperatura_Media_C": (tmax+tmin)/2,
            "Temperatura_Max_C": tmax,
            "Temperatura_Min_C": tmin,

            "temporada": temporada(data.month),

            "Mes_sin": np.sin(2*np.pi*data.month/12),
            "Mes_cos": np.cos(2*np.pi*data.month/12)

        }

        linhas.append(linha)

    futuro = pd.DataFrame(linhas)

    # Previsão de preço
    preco = modelo_preco.predict(futuro)
    
    # O modelo de oferta usa o preço previsto como variável
    futuro["PrecoPrevisto"] = preco
    
    # Previsão da oferta (categoria)
    oferta = modelo_oferta.predict(futuro)
    
    # Probabilidades da oferta
    prob_oferta = modelo_oferta.predict_proba(futuro)

    # Probabilidades da oferta
    prob_oferta = modelo_oferta.predict_proba(futuro)

    # Classes aprendidas pelo modelo
    classes_oferta = modelo_oferta.classes_

    # Converte probabilidades em score contínuo
    oferta_scores = []

    for prob in prob_oferta:

        prob_dict = dict(zip(classes_oferta, prob))

        score = (
            prob_dict.get("Baixa", 0) * 0 +
            prob_dict.get("Média", 0) * 0.5 +
            prob_dict.get("Alta", 0) * 1
        )

        oferta_scores.append(round(float(score), 2))


    categoria = produto["Categoria"]
    nome_produto = produto["Produto"]


    # Cria a categoria caso não exista
    if categoria not in previsoes["categorias"]:
        previsoes["categorias"][categoria] = {}


    # Salva o produto dentro da categoria
    previsoes["categorias"][categoria][nome_produto] = {

        "origem": produto["Origem"],

        "preco_atual": round(float(preco[0]), 2),
        "preco_medio": round(float(np.mean(preco)), 2),
        "preco_maximo": round(float(np.max(preco)), 2),
        "preco_minimo": round(float(np.min(preco)), 2),


        # Categoria predominante
        "oferta_predominante": max(
            set(oferta),
            key=list(oferta).count
        ),


        "datas": clima["time"],


        # Série de preços
        "preco": [
            round(float(x), 2)
            for x in preco
        ],


        # Categorias de oferta
        "oferta": list(oferta),


        # Novo campo para gráfico
        "oferta_score": oferta_scores
}

# ==========================
# SALVA JSON
# ==========================

with open(
    "site/dados/previsoes.json",
    "w",
    encoding="utf8"
) as f:

    json.dump(
        previsoes,
        f,
        ensure_ascii=False,
        indent=4
    )

print("Previsões geradas com sucesso!")