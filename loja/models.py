from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Produto(models.Model):
    nome = models.CharField('nome', max_length=100)
    descricao = models.TextField('descrição', blank=True)
    # DecimalField evita os erros de arredondamento que o float teria com dinheiro
    preco = models.DecimalField(
        'preço (R$)',
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    disponivel = models.BooleanField('disponível', default=True)

    class Meta:
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Pedido(models.Model):
    class Tipo(models.TextChoices):
        RETIRADA = 'retirada', 'Retirada na padaria'
        ENTREGA = 'entrega', 'Entrega'

    nome = models.CharField('nome', max_length=100)
    telefone = models.CharField('telefone', max_length=20)
    tipo = models.CharField(
        'como receber', max_length=10, choices=Tipo.choices, default=Tipo.RETIRADA
    )
    endereco = models.CharField('endereço', max_length=200, blank=True)
    criado_em = models.DateTimeField('criado em', auto_now_add=True)

    class Meta:
        verbose_name = 'pedido'
        verbose_name_plural = 'pedidos'
        ordering = ['-criado_em']

    def __str__(self):
        return f'Pedido nº {self.id} - {self.nome}'

    def total(self):
        return sum(item.subtotal() for item in self.itens.all())


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens')
    # PROTECT impede apagar um produto que já aparece em algum pedido
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, verbose_name='produto')
    quantidade = models.PositiveIntegerField('quantidade')
    # O preço é copiado para o pedido não mudar se o produto ficar mais caro depois
    preco_unitario = models.DecimalField('preço unitário (R$)', max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = 'item do pedido'
        verbose_name_plural = 'itens do pedido'

    def __str__(self):
        return f'{self.quantidade} x {self.produto}'

    def subtotal(self):
        return self.preco_unitario * self.quantidade
