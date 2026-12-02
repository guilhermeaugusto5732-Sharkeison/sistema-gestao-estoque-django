from django.urls import reverse_lazy
from django.db.models import Q, F
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from .models import Produto, Movimentacao, Categoria, Fornecedor
from .forms import ProdutoForm, MovimentacaoForm

# Página Inicial / Dashboard
class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'estoque/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Consultas para indicadores rápidos
        context['total_produtos'] = Produto.objects.exclude(ativo=False).count()
        context['produtos_baixo_estoque'] = Produto.objects.filter(
            ativo=True, 
            qt_estoque__lte=5
        )
        context['ultimas_movimentacoes'] = Movimentacao.objects.select_related('produto', 'usuario').order_by('-id')[:5]
        return context

# CRUD DE PRODUTOS(Create, Read, Update, Delete)
class ProdutoListView(LoginRequiredMixin, ListView):
    model = Produto
    template_name = 'estoque/produto_list.html'
    context_object_name = 'produtos'

    def get_queryset(self):
        # Uso obrigatório de select_related, prefetch_related e exclude
        queryset = Produto.objects.select_related('categoria').prefetch_related('fornecedores').exclude(ativo=False)
        
        # Funcionalidade de Pesquisa
        busca = self.request.GET.get('busca')
        if busca:
            queryset = queryset.filter(
                Q(nome__icontains=busca) | Q(cod_sku__icontains=busca)
            )
        return queryset.order_by('nome')

class ProdutoDetailView(LoginRequiredMixin, DetailView):
    model = Produto
    template_name = 'estoque/produto_detail.html'
    context_object_name = 'produto'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Lista o histórico de entradas/saídas apenas deste produto
        context['movimentacoes'] = self.object.movimentacoes.select_related('usuario').order_by('-id')
        return context

class ProdutoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Produto
    form_class = ProdutoForm
    template_name = 'estoque/produto_form.html'
    success_url = reverse_lazy('produto_list')
    success_message = "Produto cadastrado com sucesso!"

class ProdutoUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Produto
    form_class = ProdutoForm
    template_name = 'estoque/produto_form.html'
    success_url = reverse_lazy('produto_list')
    success_message = "Produto atualizado com sucesso!"

class ProdutoDeleteView(LoginRequiredMixin, DeleteView):
    model = Produto
    template_name = 'estoque/produto_confirm_delete.html'
    success_url = reverse_lazy('produto_list')

    def form_valid(self, form):
        messages.success(self.request, "Produto removido com sucesso!")
        return super().form_valid(form)

# MOVIMENTAÇÕES (ENTRADAS E SAÍDAS)
class MovimentacaoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Movimentacao
    form_class = MovimentacaoForm
    template_name = 'estoque/movimentacao_form.html'
    success_url = reverse_lazy('produto_list')
    success_message = "Movimentação registrada e estoque atualizado!"

    def form_valid(self, form):
        # Associa automaticamente o usuário logado à movimentação
        form.instance.usuario = self.request.user
        return super().form_valid(form)