from django.shortcuts import render


def inicio(request):
    # Monta a página inicial a partir do template
    return render(request, 'loja/inicio.html')
