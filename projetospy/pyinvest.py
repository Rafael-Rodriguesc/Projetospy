import math
import random
import datetime
import statistics
import locale

# Define o padrão da moeda brasileira 
locale.setlocale(locale.LC_ALL, '')

def main():
    print('==================== PYINVEST ====================\n')

    # Entradas do usuário
    capital = ler_valor('Capital Inicial (R$): ')
    aporte = ler_valor('Aporte Mensal (R$): ')
    meses = ler_inteiro('Prazo (meses): ')

    cdi = ler_percentual('CDI Anual (%): ')
    pcdb = ler_percentual('Percentual CDI no CDB (%): ')
    plci = ler_percentual('Percentual CDI na LCI (%): ')
    fii = ler_percentual('Rentabilidade FII (%): ')

    meta = ler_valor('Meta Financeira (R$): ')

    # Converte CDI anual para mensal
    cdi_mensal = converter_taxa(cdi)

    # Calcula cada investimento
    v_cdb = calcular_cdb(capital, aporte, cdi_mensal, pcdb, meses)
    v_lci = calcular_lci(capital, aporte, cdi_mensal, plci, meses)
    v_poup = calcular_poupanca(capital, aporte, meses)
    v_fii, mediana, desvio = calcular_fii(capital, aporte, fii, meses)

    # Gera relatório final
    gerar_relatorio(capital, aporte, meses, v_cdb, v_lci, v_poup, v_fii, mediana, desvio, meta)


# Lê os valores e aceita R$, ponto e vírgula)
def ler_valor(texto):
    while True:
        try:
            entrada = input(texto)

            # Remove o R$ espaço caso haja algum espaço em branco e ajusta para formato brasileiro
            entrada = entrada.replace('R$', '').replace(' ', '')
            entrada = entrada.replace('.', '').replace(',', '.')

            valor = float(entrada)

            # Valor positivo
            if valor <= 0:
                print('Digite um valor positivo.')
                continue

            return valor
        except:
            # Evita que o programa quebre
            print('Entrada inválida. Tente novamente.')


# Lê número inteiro (os meses)
def ler_inteiro(texto):
    while True:
        try:
            valor = int(input(texto))

            # Garante valor positivo
            if valor <= 0:
                print('Digite um número inteiro positivo.')
                continue

            return valor
        except:
            print('Entrada inválida. Tente novamente.')


# Lê percentual aceitando um numero inteiro ou acompanhado de %
def ler_percentual(texto):
    while True:
        try:
            entrada = input(texto)

            # Remove a % e ajusta o formato
            entrada = entrada.replace('%', '').replace(' ', '')
            entrada = entrada.replace(',', '.')

            valor = float(entrada) / 100  # converte para decimal

            if valor < 0:
                print('Digite um valor válido.')
                continue

            return valor
        except:
            print('Entrada inválida. Tente novamente.')


# Converte taxa anual para mensal usado nos juros compostos
def converter_taxa(anual):
    return (1 + anual) ** (1/12) - 1


# Calculo de montante com juros compostos + aportes
def calcular_montante(capital, aporte, taxa, meses):

    # Caso taxa seja 0 (sem rendimento)
    if taxa == 0:
        return capital + (aporte * meses)

    # Fórmula de juros compostos
    montante = capital * (1 + taxa) ** meses

    # Soma dos aportes mensais com juros
    montante += aporte * (((1 + taxa) ** meses - 1) / taxa)

    return montante


# Calcula imposto do CDB de acordo com o prazo
def calcular_ir_cdb(lucro, meses):
    dias = meses * 30

    # Tabela regressiva de IR
    if dias <= 180:
        return lucro * 0.225
    elif dias <= 360:
        return lucro * 0.20
    elif dias <= 720:
        return lucro * 0.175
    else:
        return lucro * 0.15


# Calcula valor final do CDB com o imposto
def calcular_cdb(capital, aporte, taxa_cdi, perc_cdi, meses):
    taxa = taxa_cdi * perc_cdi

    bruto = calcular_montante(capital, aporte, taxa, meses)

    investido = capital + (aporte * meses)
    lucro = bruto - investido

    # Evita um lucro negativo
    if lucro < 0:
        lucro = 0

    imposto = calcular_ir_cdb(lucro, meses)

    return bruto - imposto


# Calcula LCI/LCA o sem imposto
def calcular_lci(capital, aporte, taxa_cdi, perc_cdi, meses):
    taxa = taxa_cdi * perc_cdi
    return calcular_montante(capital, aporte, taxa, meses)


# Calcula a poupança 0,5% ao mês de maneira fixa
def calcular_poupanca(capital, aporte, meses):
    taxa = 0.005
    return calcular_montante(capital, aporte, taxa, meses)


# Simula FII com variação aleatória (-3% a +3%)
def simular_fii(capital, aporte, taxa, meses):
    base = calcular_montante(capital, aporte, taxa, meses)

    # Adiciona risco (variação aleatória)
    variacao = random.uniform(-0.03, 0.03)

    return base * (1 + variacao)


# Calcula FII usando estatística
def calcular_fii(capital, aporte, taxa, meses):

    # 5 simulações independentes
    v1 = simular_fii(capital, aporte, taxa, meses)
    v2 = simular_fii(capital, aporte, taxa, meses)
    v3 = simular_fii(capital, aporte, taxa, meses)
    v4 = simular_fii(capital, aporte, taxa, meses)
    v5 = simular_fii(capital, aporte, taxa, meses)

    lista = [v1, v2, v3, v4, v5]

    # Estatísticas
    media = statistics.mean(lista) # valor principal do FII
    mediana = statistics.median(lista) # valor do meio
    desvio = statistics.stdev(lista) # quanto o risco varia

    return media, mediana, desvio


# Formata valores para moeda brasileira
def formatar(valor):
    return locale.currency(valor, grouping=True)


# Cria gráfico de barras proporcional ASCII
def barra(valor, maior):
    tamanho = int((valor / maior) * 50)
    return '█' * tamanho


# Define qual investimento foi o melhor
def melhor_investimento(cdb, lci, poupanca, fii):
    melhor_nome = 'CDB'
    melhor_valor = cdb

    if lci > melhor_valor:
        melhor_nome = 'LCI/LCA'
        melhor_valor = lci

    if poupanca > melhor_valor:
        melhor_nome = 'Poupança'
        melhor_valor = poupanca

    if fii > melhor_valor:
        melhor_nome = 'FII (Média)'
        melhor_valor = fii

    return melhor_nome, melhor_valor


# Gera o relatório final
def gerar_relatorio(capital, aporte, meses, cdb, lci, poupanca, fii, mediana, desvio, meta):

    # Data atual
    hoje = datetime.datetime.now()

    # Calcula data futura do resgate
    resgate = hoje + datetime.timedelta(days=meses * 30)

    total = capital + (aporte * meses)
    maior = max(cdb, lci, poupanca, fii)

    nome, valor = melhor_investimento(cdb, lci, poupanca, fii)

    #\n para uma quebra de linha
    print('\n==================== RELATÓRIO PYINVEST ====================')

    # Mostra data e hora atual
    print('Data:', hoje.strftime('%d/%m/%Y %H:%M:%S'))

    print('Data estimada de resgate:', resgate.strftime('%d/%m/%Y'))
    print('Total investido:', formatar(total))
    print('--------------------------------------------------')

    # Resultados + gráficos
    print('CDB        :', formatar(cdb))
    print('Gráfico    :', barra(cdb, maior))

    print('LCI/LCA    :', formatar(lci))
    print('Gráfico    :', barra(lci, maior))

    print('Poupança   :', formatar(poupanca))
    print('Gráfico    :', barra(poupanca, maior))

    print('FII (Média):', formatar(fii))
    print('Gráfico    :', barra(fii, maior))

    print('--------------------------------------------------')

    # Estatísticas
    print('Estatísticas FII (Mediana):', formatar(mediana))
    print('Desvio Padrão FII:', formatar(desvio))

    # Verifica se atingiu a meta
    if valor >= meta:
        print('Meta atingida: Sim')
    else:
        print('Meta atingida: Não')

    print('\nMelhor opção:', nome, 'com', formatar(valor))


# Executa o programa
main()