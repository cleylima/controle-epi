from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import (
    Q,
    Count,
    Exists,
    OuterRef,
)
from django.db.models.deletion import ProtectedError
from django.http import HttpResponse
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)
from django.views.decorators.http import require_POST

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from .models import Funcionario
from .forms import FuncionarioForm
from entregas.models import EntregaEPI

@login_required
def listar_funcionarios(request):

    busca = request.GET.get(
        "q",
        ""
    ).strip()

    status = request.GET.get(
        "status",
        "ativos"
    )

    if status not in {
        "ativos",
        "inativos",
        "todos",
    }:
        status = "ativos"

    entregas_funcionario = (
        EntregaEPI.objects
        .filter(
            funcionario_id=OuterRef("pk")
        )
    )

    funcionarios = (
        Funcionario.objects
        .annotate(
            tem_entregas=Exists(
                entregas_funcionario
            )
        )
    )

    # =========================
    # STATUS
    # =========================

    if status == "ativos":

        funcionarios = funcionarios.filter(
            ativo=True
        )

    elif status == "inativos":

        funcionarios = funcionarios.filter(
            ativo=False
        )

    # status == todos:
    # não aplicamos filtro

    # =========================
    # PESQUISA
    # =========================

    if busca:

        funcionarios = funcionarios.filter(
            Q(
                nome__icontains=busca
            )
            |
            Q(
                cpf__icontains=busca
            )
            |
            Q(
                email__icontains=busca
            )
            |
            Q(
                setor__icontains=busca
            )
            |
            Q(
                funcao__icontains=busca
            )
        )

    funcionarios = funcionarios.order_by(
        "nome"
    )

    # =========================
    # PAGINAÇÃO
    # =========================

    paginator = Paginator(
        funcionarios,
        50
    )

    numero_pagina = request.GET.get(
        "page"
    )

    pagina = paginator.get_page(
        numero_pagina
    )

    return render(
        request,
        "funcionarios/listar.html",
        {
            "funcionarios": pagina,
            "pagina": pagina,
            "busca": busca,
            "status": status,
            "total_funcionarios": paginator.count,
        }
    )

@login_required
def novo_funcionario(request):

    if request.method == 'POST':

        form = FuncionarioForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('listar_funcionarios')

    else:
        form = FuncionarioForm()

    return render(
        request,
        'funcionarios/form.html',
        {
            'form': form
        }
    )

@login_required
def editar_funcionario(
    request,
    pk
):

    funcionario = get_object_or_404(
        Funcionario,
        pk=pk
    )

    if request.method == "POST":

        form = FuncionarioForm(
            request.POST,
            instance=funcionario
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Funcionário atualizado com sucesso."
            )

            return redirect(
                "listar_funcionarios"
            )

    else:

        form = FuncionarioForm(
            instance=funcionario
        )

    # =========================
    # ENTREGAS
    # =========================

    entregas_qs = (
        EntregaEPI.objects
        .filter(
            funcionario=funcionario
        )
        .select_related(
            "epi"
        )
        .order_by(
            "-data_entrega",
            "-id"
        )
    )

    # =========================
    # CONTADORES
    # =========================

    resumo = entregas_qs.aggregate(

        total=Count(
            "id"
        ),

        confirmadas=Count(
            "id",
            filter=Q(
                confirmado=True
            )
        ),

        pendentes=Count(
            "id",
            filter=Q(
                confirmado=False
            )
        ),
    )

    # =========================
    # EPIs ATIVOS
    # =========================

    epis_ativos = (
        entregas_qs
        .filter(
            ativo=True
        )
    )

    # =========================
    # PAGINAÇÃO DO HISTÓRICO
    # =========================

    paginator = Paginator(
        entregas_qs,
        25
    )

    pagina_entregas = (
        paginator.get_page(
            request.GET.get(
                "entregas_page"
            )
        )
    )

    return render(
        request,
        "funcionarios/form.html",
        {
            "form": form,
            "funcionario": funcionario,

            "entregas": pagina_entregas,
            "pagina_entregas": pagina_entregas,

            "total_entregas": resumo[
                "total"
            ],

            "entregas_confirmadas": resumo[
                "confirmadas"
            ],

            "entregas_pendentes": resumo[
                "pendentes"
            ],

            "epis_ativos": epis_ativos,
        }
    )


@login_required
@require_POST
def excluir_funcionario(
    request,
    pk
):

    funcionario = get_object_or_404(
        Funcionario,
        pk=pk
    )

    possui_historico = (
        EntregaEPI.objects
        .filter(
            funcionario=funcionario
        )
        .exists()
    )

    if possui_historico:

        messages.error(
            request,
            (
                "Este funcionário possui histórico de "
                "entregas e não pode ser excluído. "
                "Utilize a opção Inativar."
            )
        )

        return redirect(
            "listar_funcionarios"
        )

    try:

        funcionario.delete()

        messages.success(
            request,
            "Funcionário excluído com sucesso."
        )

    except ProtectedError:

        messages.error(
            request,
            (
                "Este funcionário possui registros "
                "relacionados e não pode ser excluído."
            )
        )

    return redirect(
        "listar_funcionarios"
    )   

@login_required
@require_POST
def alterar_status_funcionario(
    request,
    pk
):

    funcionario = get_object_or_404(
        Funcionario,
        pk=pk
    )

    funcionario.ativo = (
        not funcionario.ativo
    )

    funcionario.save(
        update_fields=[
            "ativo"
        ]
    )

    if funcionario.ativo:

        messages.success(
            request,
            (
                f"{funcionario.nome} "
                "foi reativado."
            )
        )

    else:

        messages.success(
            request,
            (
                f"{funcionario.nome} "
                "foi inativado."
            )
        )

    return redirect(
        "listar_funcionarios"
    )


@login_required
def historico_funcionario(
    request,
    pk
):

    funcionario = get_object_or_404(
        Funcionario,
        pk=pk
    )

    entregas = (
        EntregaEPI.objects
        .filter(
            funcionario=funcionario
        )
        .select_related(
            "epi"
        )
        .order_by(
            "-data_entrega",
            "-id"
        )
    )

    paginator = Paginator(
        entregas,
        50
    )

    pagina = paginator.get_page(
        request.GET.get(
            "page"
        )
    )

    return render(
        request,
        "funcionarios/historico.html",
        {
            "funcionario": funcionario,
            "entregas": pagina,
            "pagina": pagina,
        }
    )

@login_required
def gerar_ficha_epi_pdf(request, pk):

    from reportlab.platypus import Image
    from django.conf import settings
    import os

    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.styles import ParagraphStyle

    funcionario = get_object_or_404(
        Funcionario,
        pk=pk
    )

    entregas = (
        EntregaEPI.objects
        .filter(
            funcionario=funcionario
        )
        .select_related(
            "epi"
        )
        .order_by(
            "-data_entrega",
            "-id"
        )
    )

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'inline; filename=ficha_epi_{funcionario.id}.pdf'
    )

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=1.2 * cm,
        leftMargin=1.2 * cm,
        topMargin=1.2 * cm,
        bottomMargin=1.2 * cm,
    )

    styles = getSampleStyleSheet()

    estilo_normal = ParagraphStyle(
        'TextoNormal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=11,
    )

    estilo_tabela = ParagraphStyle(
        'TextoTabela',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7,
        leading=8,
        alignment=TA_LEFT,
        splitLongWords=True,
    )

    estilo_tabela_centro = ParagraphStyle(
        'TextoTabelaCentro',
        parent=estilo_tabela,
        alignment=TA_CENTER,
    )

    estilo_cabecalho = ParagraphStyle(
        'CabecalhoTabela',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=8,
        alignment=TA_CENTER,
    )

    elementos = []

    # =========================
    # TÍTULO
    # =========================

    elementos.append(
        Paragraph(
            'FICHA DE ENTREGA DE EQUIPAMENTO DE PROTEÇÃO INDIVIDUAL',
            styles['Heading2']
        )
    )

    elementos.append(Spacer(1, 20))

    # =========================
    # DADOS DO FUNCIONÁRIO
    # =========================

    elementos.append(
        Paragraph(
            f'<b>Funcionário:</b> {funcionario.nome}',
            estilo_normal
        )
    )

    elementos.append(
        Paragraph(
            f'<b>Setor:</b> {funcionario.setor}',
            estilo_normal
        )
    )

    elementos.append(
        Paragraph(
            f'<b>Função:</b> {funcionario.funcao}',
            estilo_normal
        )
    )

    # Pega a entrega mais recente apenas para
    # mostrar o status geral no cabeçalho
    ultima_entrega = entregas.first()

    if ultima_entrega:

        status = (
            'SIM'
            if ultima_entrega.confirmado
            else 'NÃO'
        )

        elementos.append(
            Paragraph(
                f'<b>Recebimento Confirmado:</b> {status}',
                estilo_normal
            )
        )

        if ultima_entrega.metodo_confirmacao:

            elementos.append(
                Paragraph(
                    '<b>Método de Confirmação:</b> '
                    f'{ultima_entrega.get_metodo_confirmacao_display()}',
                    estilo_normal
                )
            )

    elementos.append(Spacer(1, 20))

    # =========================
    # TABELA
    # =========================

    dados = [
        [
            Paragraph('QTD', estilo_cabecalho),
            Paragraph("EPI's", estilo_cabecalho),
            Paragraph('DATA DE<br/>ENTREGA', estilo_cabecalho),
            Paragraph('CA', estilo_cabecalho),
            Paragraph('IP da Confirmação', estilo_cabecalho),
            Paragraph('Token de Confirmação', estilo_cabecalho),
        ]
    ]

    for entrega in entregas:

        # Token pode ser muito grande.
        # Inserimos espaços invisíveis após os hífens para facilitar quebra.
        token = entrega.token_confirmacao or '-'
        token = token.replace('-', '-&#8203;')

        ip = entrega.ip_confirmacao or '-'

        ca = (
            entrega.epi.ca
            if entrega.epi.ca
            else '-'
        )

        dados.append([
            Paragraph(
                str(entrega.quantidade),
                estilo_tabela_centro
            ),

            Paragraph(
                entrega.epi.nome,
                estilo_tabela
            ),

            Paragraph(
                entrega.data_entrega.strftime('%d/%m/%Y'),
                estilo_tabela_centro
            ),

            Paragraph(
                str(ca),
                estilo_tabela_centro
            ),

            Paragraph(
                str(ip),
                estilo_tabela_centro
            ),

            Paragraph(
                token,
                estilo_tabela_centro
            ),
        ])

    tabela = Table(
        dados,
        colWidths=[
            0.8 * cm,   # QTD
            6.0 * cm,   # EPI
            2.0 * cm,   # DATA
            1.5 * cm,   # CA
            2.5 * cm,   # IP
            5.2 * cm,   # TOKEN
        ],
        repeatRows=1,
        hAlign='CENTER'
    )

    tabela.setStyle(
        TableStyle([
            (
                'BACKGROUND',
                (0, 0),
                (-1, 0),
                colors.HexColor('#D9EAD3')
            ),

            (
                'GRID',
                (0, 0),
                (-1, -1),
                0.5,
                colors.black
            ),

            (
                'VALIGN',
                (0, 0),
                (-1, -1),
                'MIDDLE'
            ),

            (
                'ALIGN',
                (0, 0),
                (0, -1),
                'CENTER'
            ),

            (
                'TOPPADDING',
                (0, 0),
                (-1, -1),
                4
            ),

            (
                'BOTTOMPADDING',
                (0, 0),
                (-1, -1),
                4
            ),

            (
                'LEFTPADDING',
                (0, 0),
                (-1, -1),
                3
            ),

            (
                'RIGHTPADDING',
                (0, 0),
                (-1, -1),
                3
            ),
        ])
    )

    elementos.append(tabela)

    elementos.append(Spacer(1, 25))

    # =========================
    # DECLARAÇÃO
    # =========================

    elementos.append(
        Paragraph(
            '''
            Declaro ter recebido os equipamentos de proteção
            individual descritos acima e estar ciente da
            obrigatoriedade de sua utilização.
            ''',
            estilo_normal
        )
    )

    elementos.append(Spacer(1, 35))

    doc.build(elementos)

    return response