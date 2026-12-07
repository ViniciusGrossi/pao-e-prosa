from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import PedidoForm
from .models import ItemPedido, Pedido, Produto


def inicio(request):
    # mostra a página inicial
    return render(request, 'loja/inicio.html')


def catalogo(request):
    # só os produtos disponíveis aparecem no site
    produtos = Produto.objects.filter(disponivel=True)
    return render(request, 'loja/catalogo.html', {'produtos': produtos})


def montar_carrinho(request):
    # o carrinho fica na sessão: {"id do produto": quantidade}
    quantidades = request.session.get('carrinho', {})
    produtos = Produto.objects.filter(id__in=quantidades.keys(), disponivel=True)

    itens = []
    total = 0
    for produto in produtos:
        quantidade = quantidades[str(produto.id)]
        subtotal = produto.preco * quantidade
        itens.append({'produto': produto, 'quantidade': quantidade, 'subtotal': subtotal})
        total += subtotal

    return itens, total


def carrinho(request):
    itens, total = montar_carrinho(request)
    return render(request, 'loja/carrinho.html', {'itens': itens, 'total': total})


def finalizar_pedido(request):
    itens, total = montar_carrinho(request)
    quantidades = request.session.get('carrinho', {})

    # se algum produto ficou indisponível, tira do carrinho e avisa
    mudou = len(itens) < len(quantidades)
    if mudou:
        request.session['carrinho'] = {
            str(item['produto'].id): item['quantidade'] for item in itens
        }

    if not itens:
        return redirect('loja:carrinho')

    formulario = PedidoForm(request.POST if request.method == 'POST' else None)

    if formulario.is_valid() and not mudou:
        # atomic: salva o pedido com todos os itens ou não salva nada
        with transaction.atomic():
            pedido = formulario.save()
            for item in itens:
                ItemPedido.objects.create(
                    pedido=pedido,
                    produto=item['produto'],
                    quantidade=item['quantidade'],
                    preco_unitario=item['produto'].preco,
                )
        request.session['carrinho'] = {}
        request.session['ultimo_pedido'] = pedido.id
        return redirect('loja:pedido_confirmado')

    contexto = {'formulario': formulario, 'itens': itens, 'total': total, 'mudou': mudou}
    return render(request, 'loja/finalizar_pedido.html', contexto)


def pedido_confirmado(request):
    # o número vem da sessão, assim ninguém vê o pedido de outra pessoa
    pedido = Pedido.objects.filter(id=request.session.get('ultimo_pedido')).first()
    if pedido is None:
        return redirect('loja:catalogo')
    return render(request, 'loja/pedido_confirmado.html', {'pedido': pedido})


@require_POST
def adicionar_ao_carrinho(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, disponivel=True)

    quantidades = request.session.get('carrinho', {})
    chave = str(produto.id)
    quantidades[chave] = quantidades.get(chave, 0) + 1
    # precisa atribuir de novo para o Django salvar a sessão
    request.session['carrinho'] = quantidades

    return redirect('loja:carrinho')


@require_POST
def remover_do_carrinho(request, produto_id):
    quantidades = request.session.get('carrinho', {})
    quantidades.pop(str(produto_id), None)
    request.session['carrinho'] = quantidades

    return redirect('loja:carrinho')
