from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

# A classe Categoria para selecionar o atributo categoria de um Produto
class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nome

# A classe Fornecedor sendo usada em Produto também    
class Fornecedor(models.Model):
    razao_social = models.CharField(max_length=150)
    cnpj = models.CharField(max_length=18, unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.razao_social

# A classe Produto que é a principal e a que servirá para realizar as Movimentacao
class Produto(models.Model):
    nome = models.CharField(max_length=150)
    cod_sku = models.CharField(max_length=50, unique=True, verbose_name='Código/SKU')
    qt_estoque = models.PositiveIntegerField(default=0)
    descricao = models.TextField(blank=True, null=True)
    fornecedores = models.ManyToManyField(Fornecedor, related_name='produtos', blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='produtos')
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.cod_sku} - {self.nome}"

class Movimentacao(models.Model):
    Tipo_Choices = [
        ("E" , "Entrada (Compra/Devolução)"),
        ("S" , "Saída (Venda/Perda)"),
    ]
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name="movimentacoes")
    tipo = models.CharField(max_length=1, choices=Tipo_Choices)
    qt = models.PositiveIntegerField()
    usuario = models.ForeignKey(User, on_delete=models.PROTECT)

    # O clean serve para garantir que não exista Saída de mercadorias maior que o estoque
    def clean(self):
        if self.tipo == "S" and self.produto_id:
            if self.qt>self.produto.qt_estoque:
                raise ValidationError(
                    f"Estoque insuficiente! Disponível - {self.produto.qt_estoque} unidades."
                )

    # O save serve para alterar no produto a quantidade no estoque após a operação 
    def save(self, *args, **kwargs):
        if not self.pk:
            self.clean()
            if self.tipo == "E":
                self.produto.qt_estoque += self.qt
            elif self.tipo == "S":
                self.produto.qt_estoque -= self.qt
            self.produto.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.produto.nome} ({self.quantidade})"
