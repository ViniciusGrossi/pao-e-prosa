from decimal import Decimal

from django.contrib import admin
from django.contrib.staticfiles import finders
from django.core.exceptions import ValidationError
from django.test import Client, TestCase

from .models import Pedido, Produto


class PaginaInicialTests(TestCase):
    def test_pagina_inicial_apresenta_a_padaria(self):
        resposta = self.client.get('/')

        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, 'loja/inicio.html')
        self.assertContains(resposta, '<h1>Pão &amp; Prosa</h1>', html=True)


class CatalogoTests(TestCase):
    def test_mostra_produtos_disponiveis_com_preco_em_reais(self):
        Produto.objects.create(nome='Sonho', descricao='Com creme', preco=Decimal('6.50'))

        resposta = self.client.get('/catalogo/')

        self.assertTemplateUsed(resposta, 'loja/catalogo.html')
        self.assertContains(resposta, 'Sonho')
        self.assertContains(resposta, 'Com creme')
        self.assertContains(resposta, 'R$ 6,50')

    def test_esconde_produtos_indisponiveis(self):
        Produto.objects.create(nome='Panetone', preco=Decimal('30.00'), disponivel=False)

        resposta = self.client.get('/catalogo/')

        self.assertEqual(resposta.status_code, 200)
        self.assertNotContains(resposta, 'Panetone')

    def test_avisa_quando_nao_ha_produtos(self):
        resposta = self.client.get('/catalogo/')

        self.assertContains(resposta, 'Nenhum produto disponível no momento.')

    def test_pagina_inicial_tem_link_para_o_catalogo(self):
        resposta = self.client.get('/')

        self.assertContains(resposta, 'href="/catalogo/"')


class CarrinhoTests(TestCase):
    def setUp(self):
        self.pao = Produto.objects.create(nome='Pão francês', preco=Decimal('0.80'))
        self.sonho = Produto.objects.create(nome='Sonho', preco=Decimal('6.50'))

    def adicionar(self, produto):
        return self.client.post(f'/carrinho/adicionar/{produto.id}/')

    def test_carrinho_comeca_vazio(self):
        resposta = self.client.get('/carrinho/')

        self.assertTemplateUsed(resposta, 'loja/carrinho.html')
        self.assertContains(resposta, 'Seu carrinho está vazio.')

    def test_adicionar_leva_ao_carrinho_com_o_produto(self):
        resposta = self.adicionar(self.sonho)

        self.assertRedirects(resposta, '/carrinho/')
        self.assertContains(self.client.get('/carrinho/'), 'Sonho')

    def test_soma_quantidades_e_calcula_o_total(self):
        self.adicionar(self.pao)
        self.adicionar(self.pao)
        self.adicionar(self.sonho)

        resposta = self.client.get('/carrinho/')

        quantidades = {i['produto']: i['quantidade'] for i in resposta.context['itens']}
        self.assertEqual(quantidades, {self.pao: 2, self.sonho: 1})
        self.assertEqual(resposta.context['total'], Decimal('8.10'))
        self.assertContains(resposta, 'Total: R$ 8,10')

    def test_remover_tira_o_produto_do_carrinho(self):
        self.adicionar(self.sonho)

        resposta = self.client.post(f'/carrinho/remover/{self.sonho.id}/')

        self.assertRedirects(resposta, '/carrinho/')
        self.assertContains(self.client.get('/carrinho/'), 'Seu carrinho está vazio.')

    def test_nao_altera_o_carrinho_por_link_comum(self):
        for acao in ['adicionar', 'remover']:
            resposta = self.client.get(f'/carrinho/{acao}/{self.sonho.id}/')

            self.assertEqual(resposta.status_code, 405)

    def test_nao_adiciona_produto_indisponivel(self):
        self.sonho.disponivel = False
        self.sonho.save()

        self.assertEqual(self.adicionar(self.sonho).status_code, 404)

    def test_produto_que_ficou_indisponivel_sai_da_conta(self):
        self.adicionar(self.sonho)
        self.sonho.disponivel = False
        self.sonho.save()

        resposta = self.client.get('/carrinho/')

        self.assertContains(resposta, 'Seu carrinho está vazio.')
        self.assertEqual(resposta.context['total'], 0)

    def test_botao_do_catalogo_envia_o_token_de_seguranca(self):
        # O cliente de teste normal ignora o CSRF, por isso este liga a checagem
        navegador = Client(enforce_csrf_checks=True)
        pagina = navegador.get('/catalogo/')
        self.assertContains(pagina, f'action="/carrinho/adicionar/{self.sonho.id}/"')
        self.assertContains(pagina, 'name="csrfmiddlewaretoken"')

        resposta = navegador.post(
            f'/carrinho/adicionar/{self.sonho.id}/',
            {'csrfmiddlewaretoken': str(pagina.context['csrf_token'])},
        )

        self.assertRedirects(resposta, '/carrinho/')


class PedidoTests(TestCase):
    def setUp(self):
        self.sonho = Produto.objects.create(nome='Sonho', preco=Decimal('6.50'))

    def colocar_no_carrinho(self):
        self.client.post(f'/carrinho/adicionar/{self.sonho.id}/')
        self.client.post(f'/carrinho/adicionar/{self.sonho.id}/')

    def enviar(self, **dados):
        formulario = {'nome': 'Ana', 'telefone': '(61) 99999-0000', 'tipo': 'retirada', 'endereco': ''}
        formulario.update(dados)
        return self.client.post('/pedido/', formulario)

    def test_carrinho_com_itens_tem_link_para_finalizar(self):
        self.colocar_no_carrinho()

        self.assertContains(self.client.get('/carrinho/'), 'href="/pedido/"')

    def test_formulario_mostra_o_resumo_do_pedido(self):
        self.colocar_no_carrinho()

        resposta = self.client.get('/pedido/')

        self.assertTemplateUsed(resposta, 'loja/finalizar_pedido.html')
        self.assertContains(resposta, 'Total: R$ 13,00')

    def test_carrinho_vazio_nao_gera_pedido(self):
        self.assertRedirects(self.enviar(), '/carrinho/')
        self.assertEqual(Pedido.objects.count(), 0)

    def test_pedido_valido_e_salvo_e_esvazia_o_carrinho(self):
        self.colocar_no_carrinho()

        resposta = self.enviar()

        self.assertRedirects(resposta, '/pedido/confirmado/')
        pedido = Pedido.objects.get()
        item = pedido.itens.get()
        self.assertEqual((item.produto, item.quantidade), (self.sonho, 2))
        self.assertEqual(pedido.total(), Decimal('13.00'))
        self.assertContains(self.client.get('/carrinho/'), 'Seu carrinho está vazio.')
        self.assertContains(self.client.get('/pedido/confirmado/'), f'Pedido nº {pedido.id}')

    def test_mudar_o_preco_nao_altera_pedido_antigo(self):
        self.colocar_no_carrinho()
        self.enviar()

        self.sonho.preco = Decimal('10.00')
        self.sonho.save()

        self.assertEqual(Pedido.objects.get().total(), Decimal('13.00'))

    def test_entrega_exige_endereco(self):
        self.colocar_no_carrinho()

        resposta = self.enviar(tipo='entrega')

        self.assertContains(resposta, 'Informe o endereço para a entrega.')
        self.assertEqual(Pedido.objects.count(), 0)

    def test_telefone_precisa_ter_ddd_e_numero(self):
        self.colocar_no_carrinho()

        resposta = self.enviar(telefone='abc')

        self.assertContains(resposta, 'Informe o telefone com DDD.')
        self.assertEqual(Pedido.objects.count(), 0)

    def test_avisa_se_um_produto_ficar_indisponivel_antes_de_confirmar(self):
        pao = Produto.objects.create(nome='Pão francês', preco=Decimal('0.80'))
        self.colocar_no_carrinho()
        self.client.post(f'/carrinho/adicionar/{pao.id}/')
        pao.disponivel = False
        pao.save()

        resposta = self.enviar()

        self.assertContains(resposta, 'ficou indisponível')
        self.assertEqual(Pedido.objects.count(), 0)
        # Depois do aviso, o cliente pode confirmar o resumo atualizado
        self.assertRedirects(self.enviar(), '/pedido/confirmado/')

    def test_confirmacao_nao_aparece_para_quem_nao_fez_pedido(self):
        self.colocar_no_carrinho()
        self.enviar()

        resposta = Client().get('/pedido/confirmado/')

        self.assertRedirects(resposta, '/catalogo/')

    def test_pedidos_aparecem_no_admin(self):
        self.assertTrue(admin.site.is_registered(Pedido))


class LayoutTests(TestCase):
    def test_paginas_usam_o_mesmo_layout_com_menu(self):
        for endereco in ['/', '/catalogo/', '/carrinho/']:
            with self.subTest(endereco=endereco):
                resposta = self.client.get(endereco)

                self.assertTemplateUsed(resposta, 'loja/base.html')
                self.assertContains(resposta, 'bootstrap@5.3.8/dist/css/bootstrap.min.css')
                self.assertContains(resposta, '/static/loja/estilo.css')
                self.assertContains(resposta, '<nav')
                self.assertContains(resposta, 'href="/catalogo/"')
                self.assertContains(resposta, 'href="/carrinho/"')

    def test_folha_de_estilo_existe(self):
        self.assertIsNotNone(finders.find('loja/estilo.css'))

    def test_campos_do_pedido_usam_o_visual_do_bootstrap(self):
        produto = Produto.objects.create(nome='Sonho', preco=Decimal('6.50'))
        self.client.post(f'/carrinho/adicionar/{produto.id}/')

        resposta = self.client.get('/pedido/')

        self.assertContains(resposta, 'class="form-control"', count=3)
        self.assertContains(resposta, 'class="form-check-input"', count=2)


class ProdutoTests(TestCase):
    def test_produto_novo_fica_disponivel_e_aparece_pelo_nome(self):
        produto = Produto.objects.create(nome='Pão francês', preco=Decimal('0.80'))

        self.assertTrue(produto.disponivel)
        self.assertEqual(str(produto), 'Pão francês')

    def test_preco_precisa_ser_maior_que_zero(self):
        produto = Produto(nome='Sonho', preco=Decimal('0.00'))

        with self.assertRaises(ValidationError) as erro:
            produto.full_clean()

        self.assertIn('preco', erro.exception.message_dict)

    def test_produto_pode_ser_cadastrado_no_admin(self):
        self.assertTrue(admin.site.is_registered(Produto))
