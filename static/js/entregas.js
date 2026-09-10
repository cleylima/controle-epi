let itensEntrega = [];

const btnAdicionar =
    document.getElementById("btnAdicionar");

btnAdicionar.addEventListener(
    "click",
    adicionarItem
);


function adicionarItem() {

    const epi =
        document.getElementById("id_epi");

    const quantidade =
        document.getElementById("id_quantidade");

    const motivo =
        document.getElementById("id_motivo");


    if (!epi.value) {

        alert("Selecione um EPI.");

        return;

    }


    if (
        !quantidade.value ||
        parseInt(quantidade.value) <= 0
    ) {

        alert(
            "Informe uma quantidade válida."
        );

        return;

    }


    if (!motivo.value) {

        alert(
            "Selecione o motivo da entrega."
        );

        return;

    }


    itensEntrega.push({

        epi_id:
            epi.value,

        epi_nome:
            epi.options[
                epi.selectedIndex
            ].text,

        quantidade:
            quantidade.value,

        motivo:
            motivo.value,

        motivo_texto:
            motivo.options[
                motivo.selectedIndex
            ].text

    });


    atualizarTabela();

}


function atualizarTabela() {

    const tbody =
        document.querySelector(
            "#tabelaItens tbody"
        );

    tbody.innerHTML = "";


    itensEntrega.forEach(
        (item, indice) => {

            tbody.innerHTML += `
                <tr>

                    <td>
                        ${item.epi_nome}
                    </td>

                    <td>
                        ${item.quantidade}
                    </td>

                    <td>
                        ${item.motivo_texto}
                    </td>

                    <td>

                        <button
                            type="button"
                            class="btn btn-danger btn-sm"
                            onclick="removerItem(${indice})"
                        >
                            ✖
                        </button>

                    </td>

                </tr>
            `;

        }
    );

}


function removerItem(indice) {

    itensEntrega.splice(
        indice,
        1
    );

    atualizarTabela();

}


document
    .getElementById("formEntrega")
    .addEventListener(
        "submit",
        function () {

            document
                .getElementById(
                    "itensEntrega"
                )
                .value =
                    JSON.stringify(
                        itensEntrega
                    );

        }
    );