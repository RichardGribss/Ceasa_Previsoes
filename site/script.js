const API = "http://127.0.0.1:8000";

const selectCategoria = document.getElementById("categoria");
const selectProduto = document.getElementById("produto");

let graficoPreco;
let graficoOferta;
let graficoOfertaScore;
let dadosAnalise = null;
let graficoAnalise;

const mapaOferta = {
    "Baixa": 1,
    "Média": 2,
    "Alta": 3
};
const emojisProdutos = {

    "Tomate": "🍅",
    "Batata": "🥔",
    "Cebola": "🧅",
    "Alface": "🥬",
    "Banana": "🍌",
    "Maçã": "🍎",
    "Laranja": "🍊",
    "Uva": "🍇",
    "Cenoura": "🥕",
    "Repolho": "🥬",
    "Milho": "🌽",
    "Melancia": "🍉"

};
function pegarEmojiProduto(produto) {

    return emojisProdutos[produto] || "🌱";

}

carregarCategorias();





async function carregarAnalise() {

    const resposta =
        await fetch(`${API}/analise/dados`);


    dadosAnalise =
        await resposta.json();


    


    const selectX =
        document.getElementById("colunaX");


    const selectY =
        document.getElementById("colunaY");


    selectX.innerHTML = "";
    selectY.innerHTML = "";


    // Colunas permitidas no eixo X

    dadosAnalise.colunas_x.forEach(coluna => {

        selectX.innerHTML += `
            <option value="${coluna}">
                ${coluna}
            </option>
        `;

    });


    // Colunas permitidas no eixo Y

    dadosAnalise.colunas_y.forEach(coluna => {

        selectY.innerHTML += `
            <option value="${coluna}">
                ${coluna}
            </option>
        `;

    });


    // valores iniciais

    if (dadosAnalise.colunas_x.includes("data")) {

        selectX.value = "data";

    } else {

        selectX.value = dadosAnalise.colunas_x[0];

    }


    if (dadosAnalise.colunas_y.includes("preco")) {

        selectY.value = "preco";

    } else {

        selectY.value = dadosAnalise.colunas_y[0];

    }


    gerarGraficoAnalise();

}

function atualizarGraficoAnalise() {

    if (dadosAnalise) {

        gerarGraficoAnalise();

    }

}

function gerarGraficoAnalise() {


    const colunaX =
        document.getElementById("colunaX").value;


    const colunaY =
        document.getElementById("colunaY").value;



    if (graficoAnalise)
        graficoAnalise.destroy();



    graficoAnalise =
        new Chart(

            document.getElementById("graficoAnalise"),

            {

                type: "line",

                data: {


                    labels:

                        dadosAnalise.dados.map(
                            item => item[colunaX]
                        ),


                    datasets: [{

                        label: colunaY,


                        data:

                            dadosAnalise.dados.map(
                                item => item[colunaY]
                            ),


                        borderWidth: 3,

                        tension: 0.3

                    }]


                }

            }

        );

}
function abrirAba(nome) {


    document
        .querySelectorAll(".aba")
        .forEach(aba => {

            aba.style.display = "none";

        });


    document
        .getElementById(nome)
        .style.display = "block";


    if (nome === "analise") {

        carregarAnalise();

    }

}

//========================================
// CARREGAR CATEGORIAS
//========================================

async function carregarCategorias() {

    const resposta = await fetch(`${API}/categorias`);
    const categorias = await resposta.json();

    selectCategoria.innerHTML = "";

    categorias.forEach(categoria => {
        selectCategoria.innerHTML += `
            <option value="${categoria}">
                ${categoria}
            </option>
        `;
    });

    await carregarProdutos();

}


//========================================
// CARREGAR PRODUTOS
//========================================

async function carregarProdutos() {

    const categoria = selectCategoria.value;

    const resposta = await fetch(`${API}/categoria/${categoria}`);
    const produtos = await resposta.json();

    selectProduto.innerHTML =
        `<option value="geral">Geral</option>`;

    Object.keys(produtos).forEach(produto => {

        selectProduto.innerHTML += `
            <option value="${produto}">
                ${produto}
            </option>
        `;

    });

    selectProduto.value = "geral";

    atualizarDashboard();

}

function formatarData(data) {
    const partes = data.split("-");

    const dia = partes[2];
    const mes = Number(partes[1]);

    const meses = [
        "Jan",
        "Fev",
        "Mar",
        "Abr",
        "Mai",
        "Jun",
        "Jul",
        "Ago",
        "Set",
        "Out",
        "Nov",
        "Dez"
    ];

    return `${dia} ${meses[mes - 1]}`;
}

//========================================
// PREÇO MÉDIO DA CATEGORIA
//========================================

async function carregarGraficoCategoria() {

    const categoria = selectCategoria.value;

    const resposta = await fetch(
        `${API}/categoria/${categoria}/media`
    );

    const dados = await resposta.json();


    if (graficoPreco)
        graficoPreco.destroy();


    graficoPreco = new Chart(

        document.getElementById("graficoPreco"),

        {

            type: "line",

            data: {

                labels: dados.datas.map(formatarData),

                datasets: [{

                    label: "Preço médio",

                    data: dados.preco,

                    borderWidth: 3,

                    tension: 0.3

                }]

            }

        }

    );

}


//========================================
// DASHBOARD
//========================================

async function atualizarDashboard() {

    atualizarTituloPreco();
    atualizarTituloOferta();

    if (selectProduto.value === "geral") {

        await carregarGraficoCategoria();
        await carregarGraficoOfertaCategoria();
        await carregarGraficoOfertaScore();

    } else {

        await carregarProduto();

    }

}


//========================================
// PREÇO MÉDIO DA CATEGORIA
//========================================

//========================================
// OFERTA SCORE DA CATEGORIA
//========================================

async function carregarGraficoOfertaScore() {

    const categoria = selectCategoria.value;

    const resposta = await fetch(
        `${API}/categoria/${categoria}/oferta`
    );

    const dados = await resposta.json();


    if (graficoOfertaScore)
        graficoOfertaScore.destroy();


    graficoOfertaScore = new Chart(

        document.getElementById("graficoOfertaScore"),

        {

            type: "line",

            data: {

                labels: dados.datas.map(formatarData),

                datasets: [{

                    label: "Índice de oferta",

                    data: dados.oferta_score,

                    borderWidth: 3,

                    tension: 0.3

                }]

            },


            options: {

                responsive: true,

                scales: {

                    y: {

                        min: 0,

                        max: 1,

                        ticks: {

                            stepSize: 0.2

                        }

                    }

                }

            }

        }

    );

}


//========================================
// OFERTA DA CATEGORIA
//========================================

async function carregarGraficoOfertaCategoria() {

    const categoria = selectCategoria.value;

    const resposta = await fetch(
        `${API}/categoria/${categoria}/oferta`
    );

    const dados = await resposta.json();




    if (graficoOferta)
        graficoOferta.destroy();


    graficoOferta = new Chart(

        document.getElementById("graficoOferta"),

        {

            type: "bar",

            data: {

                labels: dados.datas.map(formatarData),

                datasets: [{

                    label: "Oferta",

                    data: dados.oferta.map(x => mapaOferta[x]),

                    borderWidth: 1

                }]

            },

            options: {

                scales: {

                    y: {

                        min: 1,
                        max: 3,

                        ticks: {

                            stepSize: 1,

                            callback(value) {

                                if (value == 1)
                                    return "Baixa";

                                if (value == 2)
                                    return "Média";

                                if (value == 3)
                                    return "Alta";

                            }

                        }

                    }

                }

            }

        }

    );



    //======================
    // OFERTA SCORE
    //======================


    if (graficoOfertaScore)
        graficoOfertaScore.destroy();


    graficoOfertaScore = new Chart(
        document.getElementById("graficoOfertaScore"),
        {

            type: "line",

            data: {

                labels: dados.datas.map(formatarData),

                datasets: [{

                    label: "Índice de oferta",

                    data: dados.oferta_score,

                    borderWidth: 3,

                    tension: 0.3

                }]

            },

            options: {

                scales: {

                    y: {

                        min: 0,
                        max: 1,

                        ticks: {

                            stepSize: 0.2

                        }

                    }

                }

            }

        }
    );

}

//Titulo Preço
function atualizarTituloPreco() {

    const titulo = document.getElementById("tituloPreco");

    const categoria = selectCategoria.value;
    const produto = selectProduto.value;


    if (produto === "geral") {

        titulo.textContent =
            `🌱 Previsão de Preço Médio da Categoria - ${categoria}`;

    } else {

        const emoji = pegarEmojiProduto(produto);

        titulo.textContent =
            `${emoji} Previsão de Preço - ${produto}`;

    }

}

//========================================
// ATUALIZAR TITULOS DOS GRAFICOS DE OFERTA
//========================================

function atualizarTituloOferta() {

    const categoria = selectCategoria.value;
    const produto = selectProduto.value;


    const tituloScore = document.getElementById("tituloOfertaScore");
    const tituloOferta = document.getElementById("tituloOferta");


    if (produto === "geral") {


        tituloScore.textContent =
            `🌱 Tendência da Oferta - Categoria ${categoria}`;


        tituloOferta.textContent =
            `📦 Classificação de Oferta - Categoria ${categoria}`;


    } else {


        const emoji = pegarEmojiProduto(produto);


        tituloScore.textContent =
            `${emoji} Tendência da Oferta - ${produto}`;


        tituloOferta.textContent =
            `${emoji} Classificação de Oferta - ${produto}`;

    }

}


//========================================
// PRODUTO
//========================================

async function carregarProduto() {

    const categoria = selectCategoria.value;
    const produto = selectProduto.value;

    const resposta = await fetch(
        `${API}/produto/${categoria}/${produto}`
    );

    const dados = await resposta.json();


    //======================
    // PREÇO
    //======================

    if (graficoPreco)
        graficoPreco.destroy();


    graficoPreco = new Chart(
        document.getElementById("graficoPreco"),
        {

            type: "line",

            data: {

                labels: dados.datas.map(formatarData),

                datasets: [{

                    label: produto,

                    data: dados.preco,

                    borderWidth: 3,

                    tension: 0.3

                }]

            }

        }
    );



    //======================
    // OFERTA SCORE
    //======================

    if (graficoOferta)
        graficoOferta.destroy();


    graficoOferta = new Chart(
        document.getElementById("graficoOferta"),
        {

            type: "bar",

            data: {

                labels: dados.datas.map(formatarData),

                datasets: [{

                    label: "Oferta",

                    data: dados.oferta.map(
                        x => mapaOferta[x]
                    ),

                    borderWidth: 1

                }]

            },

            options: {

                responsive: true,

                plugins: {

                    legend: {
                        display: false
                    }

                },

                scales: {

                    y: {

                        min: 1,

                        max: 3,

                        ticks: {

                            stepSize: 1,

                            callback(value) {

                                if (value == 1)
                                    return "Baixa";

                                if (value == 2)
                                    return "Média";

                                if (value == 3)
                                    return "Alta";

                            }

                        }

                    }

                }

            }

        }
    );



    //======================
    // CARDS
    //======================

    document.getElementById("precoHoje").textContent =
        `R$ ${dados.preco_atual.toFixed(2)}`;


    document.getElementById("precoMedio").textContent =
        `R$ ${dados.preco_medio.toFixed(2)}`;


    document.getElementById("oferta").textContent =
        dados.oferta_predominante;

    document.getElementById("origemTendencia").textContent =
    `🌎${dados.origem}`;


}

//========================================
// EVENTOS
//========================================

selectCategoria.addEventListener(
    "change",
    carregarProdutos
);

selectProduto.addEventListener(
    "change",
    atualizarDashboard
);

document
    .getElementById("colunaX")
    .addEventListener(
        "change",
        atualizarGraficoAnalise
    );


document
    .getElementById("colunaY")
    .addEventListener(
        "change",
        atualizarGraficoAnalise
    );