from django.contrib import admin

from .models import ItemPedido, Pedido, Produto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'preco', 'disponivel']
    list_filter = ['disponivel']
    search_fields = ['nome']


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'nome', 'telefone', 'tipo', 'total', 'criado_em']
    list_filter = ['tipo', 'criado_em']
    search_fields = ['nome', 'telefone']
    # Mostra os itens dentro da tela do próprio pedido
    inlines = [ItemPedidoInline]
