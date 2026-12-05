from django.test import TestCase


class PaginaInicialTests(TestCase):
    def test_pagina_inicial_apresenta_a_padaria(self):
        resposta = self.client.get('/')

        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, 'loja/inicio.html')
        self.assertContains(resposta, '<h1>Pão &amp; Prosa</h1>', html=True)
