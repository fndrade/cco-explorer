"""
Módulo C - Contagem e relações de recorrência (seção 6 do enunciado).

Usa o Módulo A para ler os VTK e o teoria_numeros para organizar os
segmentos. Por padrão, os VTK são lidos de dados_modelos3D/:

    python3 moduloC.py [--entrada PASTA]

Gera resultados_moduloC.txt e tabela_moduloC.csv.
"""

import csv
import io
from contextlib import redirect_stdout
from math import comb
from statistics import median

from moduloA import TABELA1, pasta_de_entrada, processar
from teoria_numeros import preparar_segmentos


def carregar_modelo(nome, entrada):
    """Lê um modelo com o Módulo A, sem repetir as mensagens dele."""
    with redirect_stdout(io.StringIO()):
        pontos, segmentos, distancias, _ = processar(nome, entrada)

    return {
        "nome": nome,
        "segmentos": segmentos,
        "dados": preparar_segmentos(segmentos, distancias),
        "est": estatisticas_estruturais(len(pontos), segmentos),
    }


# ------------------------------------------------------------------
# C1 - Técnicas de contagem
# ------------------------------------------------------------------

def estatisticas_estruturais(n_pontos, segmentos):
    entram = [0] * n_pontos
    saem = [0] * n_pontos
    for _, u, v, _ in segmentos:
        saem[u] += 1
        entram[v] += 1

    entrada = [p for p in range(n_pontos) if entram[p] == 0 and saem[p] > 0]
    terminais = [p for p in range(n_pontos) if entram[p] > 0 and saem[p] == 0]
    bifurcacoes = [p for p in range(n_pontos) if entram[p] > 0 and saem[p] > 1]

    return {
        "V": n_pontos,
        "E": len(segmentos),
        "T": len(terminais),
        "B": len(bifurcacoes),
        "entrada": entrada,
        "terminais": terminais,
        "bifurcacoes": bifurcacoes,
    }


def verificar_pressupostos(n_pontos, segmentos):
    """Confere nos dados as hipóteses usadas para justificar as relações."""
    entram = [0] * n_pontos
    filhos = [[] for _ in range(n_pontos)]
    for _, u, v, _ in segmentos:
        filhos[u].append(v)
        entram[v] += 1

    # Percorre a rede a partir do ponto 0 para testar a conexidade.
    visitados = {0}
    pendentes = [0]
    while pendentes:
        for v in filhos[pendentes.pop()]:
            if v not in visitados:
                visitados.add(v)
                pendentes.append(v)

    return {
        "ponto 0: nenhuma entrada e uma saída":
            entram[0] == 0 and len(filhos[0]) == 1,
        "demais pontos: exatamente uma entrada":
            all(entram[p] == 1 for p in range(1, n_pontos)),
        "demais pontos: zero ou duas saídas":
            all(len(filhos[p]) in (0, 2) for p in range(1, n_pontos)),
        "todos os pontos alcançáveis a partir do ponto 0":
            len(visitados) == n_pontos,
    }


def relacoes_estruturais(est):
    V, E, T, B = est["V"], est["E"], est["T"], est["B"]
    return {
        "E = V - 1": E == V - 1,
        "V = 1 + B + T": V == 1 + B + T,
        "E = 1 + 2B (soma dos graus de saída)": E == 1 + 2 * B,
        "T = B + 1": T == B + 1,
        "V = 2T": V == 2 * T,
        "E = 2T - 1": E == 2 * T - 1,
    }


def pares_de_terminais(terminais):
    T = len(terminais)
    formula = comb(T, 2)
    enumeracao = 0
    for a in range(T):
        for b in range(a + 1, T):
            enumeracao += 1
    return formula, enumeracao


def pares_bifurcacao_terminal(bifurcacoes, terminais):
    formula = len(bifurcacoes) * len(terminais)
    enumeracao = 0
    for b in bifurcacoes:
        for t in terminais:
            enumeracao += 1
    return formula, enumeracao


def inclusao_exclusao(dados):
    """A: raio >= mediana dos raios. B: comprimento >= mediana."""
    r_med = median(s["raio"] for s in dados)
    l_med = median(s["comprimento"] for s in dados)

    A = {s["id"] for s in dados if s["raio"] >= r_med}
    B = {s["id"] for s in dados if s["comprimento"] >= l_med}

    return {
        "r_med": r_med,
        "l_med": l_med,
        "A": len(A),
        "B": len(B),
        "inter": len(A & B),
        "uniao": len(A | B),
        "confere": len(A | B) == len(A) + len(B) - len(A & B),
    }


# ------------------------------------------------------------------
# C2 - Recorrência e_(k+1) = 2 e_k + 1
# ------------------------------------------------------------------

def pela_recorrencia(e0, quantidade):
    valores = [e0]
    while len(valores) < quantidade:
        valores.append(2 * valores[-1] + 1)
    return valores


def por_iteracao(k, e0):
    """e_k = 2^k e0 + (1 + 2 + ... + 2^(k-1))."""
    return 2 ** k * e0 + sum(2 ** j for j in range(k))


def por_equacao_caracteristica(k, e0):
    """e_k = alfa 2^k - 1, com alfa = e0 + 1."""
    return (e0 + 1) * 2 ** k - 1


# ------------------------------------------------------------------
# Saída dos resultados
# ------------------------------------------------------------------

def titulo(texto):
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def situacao(ok):
    return "OK" if ok else "FALHOU"


def exibir_c11(modelos):
    titulo("C1.1 - Quantidades e relações estruturais")
    print(f"{'arquivo':<22}{'T':>6}{'B':>6}{'|V|':>7}{'|E|':>7}  Tabela 1")

    for m in modelos:
        e = m["est"]
        confere = (e["V"], e["E"], e["T"], e["B"]) == TABELA1[m["nome"]]
        print(f"{m['nome']:<22}{e['T']:>6}{e['B']:>6}{e['V']:>7}"
              f"{e['E']:>7}  {situacao(confere)}")

    print("\nHipóteses verificadas nos seis arquivos:")
    pressupostos = [
        verificar_pressupostos(m["est"]["V"], m["segmentos"])
        for m in modelos
    ]
    for hipotese in pressupostos[0]:
        ok = all(p[hipotese] for p in pressupostos)
        print(f"  [{situacao(ok)}] {hipotese}")

    print("\nRelações verificadas nos seis arquivos:")
    relacoes = [relacoes_estruturais(m["est"]) for m in modelos]
    for relacao in relacoes[0]:
        ok = all(r[relacao] for r in relacoes)
        print(f"  [{situacao(ok)}] {relacao}")

    print("""
Origem estrutural (válida sob as hipóteses acima):
  - Cada ponto, exceto a entrada, é destino de exatamente um segmento,
    logo |E| = |V| - 1.
  - Cada ponto é a entrada, uma bifurcação ou um terminal,
    logo |V| = 1 + B + T.
  - Somando as saídas: a entrada tem 1, cada bifurcação tem 2 e cada
    terminal tem 0, logo |E| = 1 + 2B.
  - Igualando: (1 + B + T) - 1 = 1 + 2B, logo T = B + 1.
    Consequentemente, |V| = 2T e |E| = 2T - 1.""")


def exibir_c12_c13(modelos):
    titulo("C1.2 - Pares de terminais")
    print("A ordem não importa e não há repetição, pois {t1, t2} = {t2, t1}")
    print("e t1 != t2. Portanto, usa-se a combinação C(T, 2) = T(T-1)/2.\n")

    for m in modelos:
        T = m["est"]["T"]
        formula, enumeracao = pares_de_terminais(m["est"]["terminais"])
        print(f"{m['nome']}: C({T}, 2) = {formula} | enumeração: "
              f"{enumeracao} | {situacao(formula == enumeracao)}")

    titulo("C1.3 - Pares ordenados (bifurcação, terminal)")
    print("Princípio multiplicativo: há B escolhas para b e, para cada uma,")
    print("T escolhas para t. A posição no par define o papel de cada ponto.\n")

    for m in modelos:
        e = m["est"]
        formula, enumeracao = pares_bifurcacao_terminal(
            e["bifurcacoes"], e["terminais"]
        )
        print(f"{m['nome']}: {e['B']} x {e['T']} = {formula} | enumeração: "
              f"{enumeracao} | {situacao(formula == enumeracao)}")


def exibir_c14(modelo):
    r = inclusao_exclusao(modelo["dados"])
    total = len(modelo["dados"])

    titulo(f"C1.4 - Inclusão-exclusão ({modelo['nome']})")
    print(f"Mediana dos raios (r_med):        {r['r_med']:.6f}")
    print(f"Mediana dos comprimentos (l_med): {r['l_med']:.6f}")
    print(f"A = {{i : r_i >= r_med}}   |A| = {r['A']}")
    print(f"B = {{i : l_i >= l_med}}   |B| = {r['B']}")
    print(f"|A inter B| = {r['inter']}")
    print(f"|A união B| = {r['uniao']}")
    print(f"{r['A']} + {r['B']} - {r['inter']} = "
          f"{r['A'] + r['B'] - r['inter']}  [{situacao(r['confere'])}]")

    print(f"""
Interpretação: dos {total} segmentos,
  - {r['inter']} têm raio e comprimento maiores ou iguais às medianas;
  - {r['A'] - r['inter']} atendem somente ao critério do raio;
  - {r['B'] - r['inter']} atendem somente ao critério do comprimento;
  - {total - r['uniao']} estão abaixo das duas medianas.
A união conta quem atende a pelo menos um critério; a interseção é
subtraída porque foi contada em |A| e também em |B|.""")


def exibir_c2(modelos):
    e = [m["est"]["E"] for m in modelos]
    e0 = e[0]

    titulo("C2.1 - Tabela e recorrência")
    print(f"{'k':>2}{'Nterm':>8}{'|V|':>7}{'e_k':>7}{'B':>6}{'T':>6}"
          f"{'e_k - 2e_(k-1)':>18}")
    for k, m in enumerate(modelos):
        est = m["est"]
        resto = "-" if k == 0 else e[k] - 2 * e[k - 1]
        print(f"{k:>2}{16 * 2 ** k:>8}{est['V']:>7}{e[k]:>7}{est['B']:>6}"
              f"{est['T']:>6}{resto:>18}")

    print(f"""
A última coluna é constante e igual a 1. Recorrência proposta:
    e_0 = {e0}
    e_k = 2 e_(k-1) + 1,   k = 1, ..., 5""")

    titulo("C2.2 - Solução por iteração")
    print(f"""e_k = 2 e_(k-1) + 1
    = 2 (2 e_(k-2) + 1) + 1 = 2^2 e_(k-2) + 2 + 1
    = 2^3 e_(k-3) + 2^2 + 2 + 1
    ...
    = 2^k e_0 + (2^(k-1) + ... + 2 + 1)      (progressão geométrica)
    = {e0} . 2^k + 2^k - 1
    = {e0 + 1} . 2^k - 1""")

    titulo("C2.3 - Equação característica")
    print(f"""Recorrência linear não homogênea de 1ª ordem: e_k - 2 e_(k-1) = 1.
  Parte homogênea:  r - 2 = 0, logo r = 2 e e_k(h) = alfa . 2^k
  Parte particular: e_k(p) = c, logo c - 2c = 1 e c = -1
  Solução geral:    e_k = alfa . 2^k - 1
  Condição inicial: alfa - 1 = {e0}, logo alfa = {e0 + 1}
  Solução:          e_k = {e0 + 1} . 2^k - 1
As duas soluções coincidem.
""")

    recorrencia = pela_recorrencia(e0, len(e))
    print(f"{'k':>2}{'arquivo':>10}{'recorrência':>14}{'iteração':>11}"
          f"{'característica':>17}")
    confere = True
    for k in range(len(e)):
        iteracao = por_iteracao(k, e0)
        caracteristica = por_equacao_caracteristica(k, e0)
        ok = e[k] == recorrencia[k] == iteracao == caracteristica
        confere = confere and ok
        print(f"{k:>2}{e[k]:>10}{recorrencia[k]:>14}{iteracao:>11}"
              f"{caracteristica:>17}  {situacao(ok)}")
    print(f"Os seis valores reais são reproduzidos: {situacao(confere)}")

    titulo("C2.4 - Segunda relação: T_k = B_k + 1")
    for k, m in enumerate(modelos):
        est = m["est"]
        print(f"k={k}: {est['T']} = {est['B']} + 1  "
              f"[{situacao(est['T'] == est['B'] + 1)}]")

    print("""
Pressupostos para generalizar:
  - rede conexa e sem ciclos, com uma única entrada de uma só saída;
  - todo outro ponto tem exatamente um pai;
  - toda bifurcação tem exatamente duas saídas e todo terminal, nenhuma.
Com trifurcações ou anastomoses, a relação pode deixar de valer.

Como Nterm = T = 16 . 2^k, a relação |E| = 2T - 1 dá e_k = 32 . 2^k - 1,
o que explica estruturalmente a recorrência.

Limites: a recorrência relaciona contagens globais de seis modelos. Ela
não demonstra que os mesmos segmentos persistem de um arquivo para o
seguinte, nem é uma lei fisiológica de crescimento.""")


def salvar_tabela(modelos, caminho="tabela_moduloC.csv"):
    e0 = modelos[0]["est"]["E"]
    with open(caminho, "w", newline="", encoding="utf-8") as saida:
        escritor = csv.writer(saida)
        escritor.writerow(["k", "Nterm", "V", "e_k", "B", "T",
                           "e_k_formula"])
        for k, m in enumerate(modelos):
            est = m["est"]
            escritor.writerow([
                k, 16 * 2 ** k, est["V"], est["E"], est["B"], est["T"],
                por_equacao_caracteristica(k, e0),
            ])


def main():
    # TABELA1 já está em ordem crescente de Nterm (k = 0, ..., 5).
    entrada = pasta_de_entrada()
    modelos = [carregar_modelo(nome, entrada) for nome in TABELA1]
    por_nome = {m["nome"]: m for m in modelos}

    selecionados = [
        por_nome["tree3D_Nterm016.vtk"],
        por_nome["tree3D_Nterm128.vtk"],
    ]

    relatorio = io.StringIO()
    with redirect_stdout(relatorio):
        exibir_c11(modelos)
        exibir_c12_c13(selecionados)
        exibir_c14(por_nome["tree3D_Nterm128.vtk"])
        exibir_c2(modelos)

    print(relatorio.getvalue())

    with open("resultados_moduloC.txt", "w", encoding="utf-8") as saida:
        saida.write(relatorio.getvalue())
    salvar_tabela(modelos)


if __name__ == "__main__":
    main()