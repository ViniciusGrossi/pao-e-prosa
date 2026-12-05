from django.urls import path

from . import views

app_name = 'loja'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('carrinho/', views.carrinho, name='carrinho'),
    path('carrinho/adicionar/<int:produto_id>/', views.adicionar_ao_carrinho, name='adicionar'),
    path('carrinho/remover/<int:produto_id>/', views.remover_do_carrinho, name='remover'),
    path('pedido/', views.finalizar_pedido, name='finalizar_pedido'),
    path('pedido/confirmado/', views.pedido_confirmado, name='pedido_confirmado'),
]
