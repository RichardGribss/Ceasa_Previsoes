import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import (
    train_test_split,
    cross_val_predict
)
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import GradientBoostingRegressor

from sklearn.metrics import (
    classification_report,
    roc_auc_score,
    accuracy_score,
    f1_score,
    r2_score,
    mean_absolute_error,
    mean_squared_error
)

####################################################
# LEITURA DA BASE
####################################################

df = pd.read_csv("ceasa_com_clima.csv")

####################################################
# TRATAMENTO
####################################################

df["Data"] = pd.to_datetime(df["Data"])

# Mês cíclico
df["Mes_sin"] = np.sin(2*np.pi*df["Mes"]/12)
df["Mes_cos"] = np.cos(2*np.pi*df["Mes"]/12)

####################################################
#==============================
# GRADIENT BOOSTING - PREÇO
#==============================
####################################################

# alvo
y = df["PrecoMedio"]

# Features
X = df.drop(columns=[
    "PrecoMin",
    "PrecoMedio",
    "PrecoMax",
    "Oferta",
    "Qualidade",
    "Data"
])

categoricas = [
    "Produto",
    "Categoria",
    "Origem",
    "Unidade",
    "DiaSemana",
    "temporada"
]

numericas = [c for c in X.columns if c not in categoricas]

preprocessador = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categoricas),
        ("num", "passthrough", numericas)
    ]
)

modelo_preco = Pipeline([
    ("prep", preprocessador),
    ("modelo", GradientBoostingRegressor(
        random_state=42,
        n_estimators=300,
        learning_rate=0.05,
        max_depth=3
    ))
])

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42
)

modelo_preco.fit(X_train, y_train)

pred = modelo_preco.predict(X_test)

X_preco = df.drop(columns=[
    "PrecoMin",
    "PrecoMedio",
    "PrecoMax",
    "Oferta",
    "Qualidade",
    "Data"
])

df["PrecoPrevisto"] = cross_val_predict(
    modelo_preco,
    X_preco,
    df["PrecoMedio"],
    cv=5,
    n_jobs=-1
)

# Treina novamente em toda a base para salvar o modelo
modelo_preco.fit(X_preco, df["PrecoMedio"])

rmse = np.sqrt(mean_squared_error(y_test, pred))

print()
print("="*60)
print("GRADIENT BOOSTING - PREÇO MÉDIO")
print("="*60)

print("R² :", r2_score(y_test, pred))
print("RMSE :", rmse)
print("MAE :", mean_absolute_error(y_test, pred))

####################################################
#==============================
# RANDOM FOREST - OFERTA
#==============================
####################################################

# alvo
y = df["Oferta"]

# Features

X = df.drop(columns=[
    "Oferta",
    "Qualidade",
    "PrecoMin",
    "PrecoMedio",
    "PrecoMax",
    "Data"
])

# Adiciona o preço previsto

X["PrecoPrevisto"] = df["PrecoPrevisto"]

categoricas = [
    "Produto",
    "Categoria",
    "Origem",
    "Unidade",
    "DiaSemana",
    "temporada"
]

numericas = [
    c for c in X.columns 
    if c not in categoricas
]


preprocessador = ColumnTransformer(
    transformers=[
        (
            "cat",
            OneHotEncoder(handle_unknown="ignore"),
            categoricas
        ),
        (
            "num",
            "passthrough",
            numericas
        )
    ]
)


modelo_oferta = Pipeline([
    (
        "prep",
        preprocessador
    ),
    (
        "modelo",
        RandomForestClassifier(
            n_estimators=300,
            random_state=42,
            n_jobs=-1,
            class_weight="balanced"
        )
    )
])


X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    stratify=y,
    random_state=42
)


modelo_oferta.fit(
    X_train,
    y_train
)

pred = modelo_oferta.predict(X_test)
prob = modelo_oferta.predict_proba(X_test)

print("="*60)
print("RANDOM FOREST - OFERTA")
print("="*60)

print("Accuracy:", accuracy_score(y_test, pred))
print("F1 Macro:", f1_score(y_test, pred, average="macro"))
print("ROC AUC:", roc_auc_score(
    y_test,
    prob,
    multi_class="ovr",
    average="macro"
))

print()
print(classification_report(y_test, pred))



import joblib

joblib.dump(modelo_preco, "modelos/modelo_preco.joblib")
joblib.dump(modelo_oferta, "modelos/modelo_oferta.joblib")