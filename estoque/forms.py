from django import forms
from .models import Produto, Categoria, Fornecedor, Movimentacao

# A classe que gera os formulários do produto
class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = [
            'nome', 'cod_sku', 'categoria', 'fornecedores', 
            'preco', 'qt_estoque', 'ativo'
        ]
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'form-control'}),
            'cod_sku': forms.TextInput(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'fornecedores': forms.SelectMultiple(attrs={'class': 'form-select', 'size': '4'}),
            'preco': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'qt_estoque': forms.NumberInput(attrs={'class': 'form-control'}),
            'ativo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

# Formulários das movimentações
class MovimentacaoForm(forms.ModelForm):
    class Meta:
        model = Movimentacao
        fields = ['produto', 'tipo', 'qt']
        widgets = {
            'produto': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'qt': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }

    # Salva-guarda para impedir movimentações de quantidades nulas ou negativas
    def clean_qt(self):
        qtd = self.cleaned_data.get('qt')
        if qtd <= 0:
            raise forms.ValidationError("A quantidade deve ser maior que zero.")
        return qtd