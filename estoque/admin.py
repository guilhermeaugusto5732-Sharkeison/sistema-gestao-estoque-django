from django.contrib import admin
from .models import Produto, Categoria, Fornecedor, Movimentacao

admin.site.register(Produto)
admin.site.register(Categoria)
admin.site.register(Fornecedor)
admin.site.register(Movimentacao)
