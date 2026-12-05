from django import forms

from .models import Pedido


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['nome', 'telefone', 'tipo', 'endereco']
        # As classes "form-..." são do Bootstrap
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'name'}),
            'telefone': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'tel'}),
            'tipo': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'endereco': forms.TextInput(
                attrs={'class': 'form-control', 'autocomplete': 'street-address'}
            ),
        }
        help_texts = {'endereco': 'Preencha somente se escolher entrega.'}

    def clean_telefone(self):
        telefone = self.cleaned_data['telefone']
        digitos = [caractere for caractere in telefone if caractere.isdigit()]
        # DDD (2 dígitos) mais o número (8 ou 9 dígitos)
        if len(digitos) not in (10, 11):
            raise forms.ValidationError('Informe o telefone com DDD.')
        return telefone

    def clean(self):
        dados = super().clean()
        if dados.get('tipo') == Pedido.Tipo.ENTREGA and not dados.get('endereco'):
            self.add_error('endereco', 'Informe o endereço para a entrega.')
        elif dados.get('tipo') == Pedido.Tipo.RETIRADA:
            dados['endereco'] = ''
        return dados
