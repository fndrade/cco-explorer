"""
Módulo D - Relações, representações e propriedades (seção 7 do enunciado).

Usa o Módulo A para ler os VTK e o teoria_numeros para retomar as classes
modulares do Módulo B. Por padrão, os VTK são lidos de dados_modelos3D/:

    python3 moduloD.py [--entrada PASTA]

Gera resultados_moduloD.txt, pares_R.csv, matriz_R_Nterm016.csv e
fecho_Nterm016.csv.
"""

import csv
import io
import textwrap
from contextlib import redirect_stdout

from moduloA import TABELA1, pasta_de_entrada, processar
from teoria_numeros import (
    criar_classes_modulares,
    preparar_segmentos,
    validar_particao,
)


def carregar_modelo(nome, entrada):
    """Lê um modelo com o Módulo A, sem repetir as mensagens dele."""
    with redirect_stdout(io.StringIO()):
        pontos, segmentos, distancias, _ = processar(nome, entrada)

    return {
        "nome": nome,
        "V": set(range(len(pontos))),
        "R": relacao_pai_filho(segmentos),
        "dados": preparar_segmentos(segmentos, distancias),
    }


# ------------------------------------------------------------------
# Relações como conjuntos de pares ordenados
# ------------------------------------------------------------------

def relacao_pai_filho(segmentos):
    return {(u, v) for _, u, v, _ in segmentos}


def dominio(R):
    return {a for a, _ in R}


def imagem(R):
    return {b for _, b in R}


def inversa(R):
    return {(b, a) for a, b in R}


def matriz_da_relacao(R, n):
    A = [[0] * n for _ in range(n)]
    for u, v in R:
        A[u][v] = 1
    return A


def sucessores(R):
    """Para cada a, a lista dos b tais que (a, b) está em R."""
    tabela = {}
    for a, b in sorted(R):
        tabela.setdefault(a, []).append(b)
    return tabela


# Cada teste devolve None se a propriedade vale, ou um contraexemplo.

def contraexemplo_reflexiva(R, S):
    for x in sorted(S):
        if (x, x) not in R:
            return x
    return None


def contraexemplo_simetrica(R):
    for a, b in sorted(R):
        if (b, a) not in R:
            return a, b
    return None


def contraexemplo_antissimetrica(R):
    for a, b in sorted(R):
        if a != b and (b, a) in R:
            return a, b
    return None


def contraexemplo_transitiva(R):
    seguintes = sucessores(R)
    for a, b in sorted(R):
        for c in seguintes.get(b, []):
            if (a, c) not in R:
                return a, b, c
    return None


def fecho_transitivo(R):
    """Acrescenta (u, w) se há (u, v) e (v, w), até não surgir par novo."""
    fecho = set(R)
    rodadas = 0
    while True:
        seguintes = sucessores(fecho)
        novos = {
            (u, w) for u, v in fecho for w in seguintes.get(v, [])
        } - fecho
        if not novos:
            return fecho, rodadas
        fecho |= novos
        rodadas += 1


def funcao_pai(R, V):
    """Lista os pais de cada ponto diferente de 0."""
    pais = {v: [] for v in sorted(V) if v != 0}
    for u, v in sorted(R):
        pais.setdefault(v, []).append(u)
    return pais


def caminho_desde_a_entrada(pais, v):
    caminho = [v]
    while caminho[-1] != 0:
        caminho.append(pais[caminho[-1]][0])
    return caminho[::-1]


# ------------------------------------------------------------------
# Saída dos resultados
# ------------------------------------------------------------------

def titulo(texto):
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def situacao(ok):
    return "OK" if ok else "FALHOU"


def conjunto(elementos):
    texto = "{" + ", ".join(str(x) for x in sorted(elementos)) + "}"
    return textwrap.fill(texto, 70, subsequent_indent=" ")


def lista_de_pares(pares):
    texto = ", ".join(f"({a}, {b})" for a, b in sorted(pares))
    return textwrap.fill("{" + texto + "}", 70, subsequent_indent=" ",
                         break_long_words=False)


def exibir_d1(m):
    V, R = m["V"], m["R"]
    titulo(f"D1 - Relação pai-filho ({m['nome']})")
    print("R = {(u, v) em V x V : existe um segmento orientado de u para v}")
    print(f"|V| = {len(V)}   |R| = {len(R)}")
    print(f"Exemplos de pares: {lista_de_pares(sorted(R)[:5])}")
    print(f"\ndom(R), pontos com pelo menos um filho ({len(dominio(R))}):")
    print(conjunto(dominio(R)))
    print(f"\nim(R), pontos que têm pai ({len(imagem(R))}):")
    print(conjunto(imagem(R)))
    print(f"\nim(R) = V - {{0}}: {situacao(imagem(R) == V - {0})}")


def exibir_d2(m, modelos):
    R, n = m["R"], len(m["V"])
    A = matriz_da_relacao(R, n)
    uns = sum(sum(linha) for linha in A)

    titulo(f"D2 - Representações ({m['nome']})")
    print("(i) Lista dos pares de R:")
    print(lista_de_pares(R))
    print(f"\n(ii) Matriz A {n} x {n}, com a_uv = 1 se (u, v) está em R.")
    print("Linha = u, coluna = v; o ponto representa 0.\n")
    for u, linha in enumerate(A):
        print(f"{u:>3} " + " ".join("1" if x else "." for x in linha))
    print(f"\nEntradas iguais a 1: {uns} = |E| "
          f"[{situacao(uns == len(m['dados']))}]")

    print("\nListas de pares dos seis modelos (arquivo pares_R.csv):")
    for outro in modelos:
        ok = len(outro["R"]) == len(outro["dados"])
        print(f"  {outro['nome']}: {len(outro['R'])} pares "
              f"[{situacao(ok)}]")


def exibir_propriedades(nome, R, V):
    """Mostra o resultado dos quatro testes com o contraexemplo achado."""
    print(f"\nPropriedades {nome}:")

    x = contraexemplo_reflexiva(R, V)
    if x is None:
        print("  Reflexiva: SIM")
    else:
        print(f"  Reflexiva: NÃO, pois ({x}, {x}) não pertence.")

    par = contraexemplo_simetrica(R)
    if par is None:
        print("  Simétrica: SIM")
    else:
        a, b = par
        print(f"  Simétrica: NÃO, pois ({a}, {b}) pertence e "
              f"({b}, {a}) não.")

    par = contraexemplo_antissimetrica(R)
    if par is None:
        print("  Antissimétrica: SIM, não há a != b com (a, b) e (b, a).")
    else:
        print(f"  Antissimétrica: NÃO, contraexemplo {par}.")

    terno = contraexemplo_transitiva(R)
    if terno is None:
        print("  Transitiva: SIM")
    else:
        a, b, c = terno
        print(f"  Transitiva: NÃO, pois ({a}, {b}) e ({b}, {c}) pertencem "
              f"e ({a}, {c}) não.")


def exibir_d3(m, modelos):
    R, V = m["R"], m["V"]
    titulo(f"D3 - Propriedades da relação ({m['nome']})")
    exibir_propriedades("de R", R, V)
    exibir_propriedades("de R^-1 (relação filho-pai)", inversa(R), V)

    R1 = inversa(R)
    print(f"""
Justificativas:
  - Nenhum segmento liga um ponto a ele mesmo (R é irreflexiva).
  - Os segmentos são orientados da região proximal para a distal; o
    par contrário nunca aparece. Por isso R é antissimétrica.
  - R relaciona só pai e filho: o avô não é pai do neto.
  - R^-1 = {{(v, u) : (u, v) em R}} tem as mesmas quatro respostas, e sua
    matriz é a transposta de A.
  - dom(R^-1) = im(R): {situacao(dominio(R1) == imagem(R))};  \
im(R^-1) = dom(R): {situacao(imagem(R1) == dominio(R))}""")

    iguais = all(
        contraexemplo_reflexiva(o["R"], o["V"]) is not None
        and contraexemplo_simetrica(o["R"]) is not None
        and contraexemplo_antissimetrica(o["R"]) is None
        and contraexemplo_transitiva(o["R"]) is not None
        for o in modelos
    )
    print(f"\nMesmo resultado para R nos seis modelos: {situacao(iguais)}")


def exibir_d4(m, modelos):
    R, V = m["R"], m["V"]
    pais = funcao_pai(R, V)

    titulo(f"D4 - Função pai p: V - {{0}} -> V ({m['nome']})")
    print("É função se todo v != 0 tem pelo menos um pai (existência) e no")
    print("máximo um (unicidade).\n")
    for o in modelos:
        p = funcao_pai(o["R"], o["V"])
        existe = all(len(p[v]) >= 1 for v in o["V"] - {0})
        unico = all(len(lista) <= 1 for lista in p.values())
        sem_pai = 0 not in imagem(o["R"])
        print(f"{o['nome']}: existência {situacao(existe)}, unicidade "
              f"{situacao(unico)}, ponto 0 sem pai {situacao(sem_pai)}")

    if not all(len(lista) == 1 for lista in pais.values()):
        print("\nConclusão: p NÃO é uma função neste arquivo.")
        return

    print(f"\nValores de p em {m['nome']} (v: p(v)):")
    print(textwrap.fill(
        ", ".join(f"{v}: {lista[0]}" for v, lista in pais.items()), 70
    ))

    filhos = sucessores(R)
    u, irmaos = next((u, f) for u, f in filhos.items() if len(f) >= 2)
    terminal = min(V - dominio(R))
    print(f"""
Conclusão: p É uma função, pois cada v != 0 aparece exatamente uma vez
como segundo elemento de um par de R.
  - Não é injetora: p({irmaos[0]}) = p({irmaos[1]}) = {u}.
  - Não é sobrejetora: o terminal {terminal} não é pai de nenhum ponto.""")


def exibir_d5(m):
    V, R = m["V"], m["R"]
    fecho, rodadas = fecho_transitivo(R)
    ordem = fecho | {(v, v) for v in V}
    pais = funcao_pai(R, V)
    filhos = sucessores(R)

    titulo(f"D5 - Fecho transitivo e ordem parcial ({m['nome']})")
    print("Procedimento: partir de R e acrescentar (u, w) sempre que houver")
    print("(u, v) e (v, w), repetindo até não surgirem pares novos.")
    print(f"Rodadas com pares novos: {rodadas}")
    print(f"|R| = {len(R)}   |R+| = {len(fecho)}   "
          f"|ordem| = |R+| + |V| = {len(ordem)}")

    # Exemplo verificado: o caminho mais longo até um terminal.
    caminhos = [caminho_desde_a_entrada(pais, t)
                for t in sorted(V - dominio(R))]
    longo = max(caminhos, key=len)
    print("\nExemplo de ancestralidade indireta (arquivo fecho_Nterm016.csv):")
    print("  Caminho em R: " + " -> ".join(str(v) for v in longo))
    for v in longo[2:]:
        print(f"  ({longo[0]}, {v}) em R+: {(longo[0], v) in fecho}; "
              f"em R: {(longo[0], v) in R}")

    exibir_propriedades("da ordem (R+ união identidade)", ordem, V)

    sem_ciclo = all((v, v) not in fecho for v in V)
    conexa = all((0, v) in fecho for v in V - {0})
    print(f"""
Justificativa de que é uma ordem parcial:
  - Reflexiva: a identidade {{(v, v)}} foi incluída.
  - Transitiva: R+ é transitivo e unir a identidade mantém isso.
  - Antissimétrica: se u <= v e v <= u com u != v, então (u, u) estaria
    em R+, ou seja, haveria um ciclo. Nenhum (v, v) está em R+ \
[{situacao(sem_ciclo)}].
  O ponto 0 é ancestral de todos os outros [{situacao(conexa)}].""")

    a, b = next(f for f in filhos.values() if len(f) >= 2)[:2]
    incomparaveis = (a, b) not in ordem and (b, a) not in ordem
    terminais = sorted(V - dominio(R))
    pares = [(s, t) for i, s in enumerate(terminais)
             for t in terminais[i + 1:]]
    soltos = sum((s, t) not in ordem and (t, s) not in ordem
                 for s, t in pares)
    print(f"""
Por que não é uma ordem total: os irmãos {a} e {b} são incomparáveis, pois
nem {a} <= {b} nem {b} <= {a} [{situacao(incomparaveis)}]. Cada um é filho de um
mesmo ponto e nenhum é ancestral do outro. Em geral, toda bifurcação gera
um par assim. Também são incomparáveis {soltos} dos {len(pares)} pares de \
terminais.""")


def exibir_d6(m):
    dados = m["dados"]
    S = {s["id"] for s in dados}
    relacao = {(i, j) for i in S for j in S if (i - j) % 7 == 0}
    classes = criar_classes_modulares(dados, modulo=7)

    titulo(f"D6 - Equivalência modular ({m['nome']})")
    print(f"S = {{0, ..., {len(S) - 1}}} e i ~ j <=> i = j (mod 7), "
          "isto é, 7 divide i - j.")
    print("""
Demonstração:
  Reflexiva:  i - i = 0 = 7 . 0, logo i ~ i.
  Simétrica:  se i - j = 7k, então j - i = 7(-k), logo j ~ i.
  Transitiva: se i - j = 7k e j - l = 7q, então i - l = 7(k + q),
              logo i ~ l.""")

    print("\nVerificação computacional sobre todos os elementos de S:")
    print(f"  Reflexiva:  "
          f"{situacao(contraexemplo_reflexiva(relacao, S) is None)}")
    print(f"  Simétrica:  "
          f"{situacao(contraexemplo_simetrica(relacao) is None)}")
    print(f"  Transitiva: "
          f"{situacao(contraexemplo_transitiva(relacao) is None)}")

    print("\nClasses de equivalência (pela divisão euclidiana, i = 7q + r "
          "com\n0 <= r < 7, há exatamente sete):")
    mesmas = True
    for r, segmentos in classes.items():
        ids = sorted(s["id"] for s in segmentos)
        classe = sorted(j for i, j in relacao if i == r)
        mesmas = mesmas and ids == classe
        print(f"  [{r}] = C{r} = {{{ids[0]}, {ids[1]}, {ids[2]}, ..., "
              f"{ids[-1]}}}   |C{r}| = {len(ids)}")

    soma = sum(len(c) for c in classes.values())
    print(f"""
[r] coincide com C{{r}} do Módulo B: {situacao(mesmas)}
As classes formam uma partição de S: \
{situacao(validar_particao(classes, dados, modulo=7))}
Soma das classes: {soma} = |E| [{situacao(soma == len(S))}]
O conjunto quociente é S/~ = {{C0, C1, ..., C6}}.""")


def salvar_csv(caminho, cabecalho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8") as saida:
        escritor = csv.writer(saida)
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def salvar_arquivos(modelos, m16):
    salvar_csv(
        "pares_R.csv", ["arquivo", "u", "v"],
        [(m["nome"], u, v) for m in modelos for u, v in sorted(m["R"])],
    )

    n = len(m16["V"])
    A = matriz_da_relacao(m16["R"], n)
    salvar_csv(
        "matriz_R_Nterm016.csv", ["u/v"] + list(range(n)),
        [[u] + linha for u, linha in enumerate(A)],
    )

    fecho, _ = fecho_transitivo(m16["R"])
    salvar_csv(
        "fecho_Nterm016.csv", ["ancestral", "descendente", "pai_direto"],
        [(u, v, (u, v) in m16["R"]) for u, v in sorted(fecho)],
    )


def main():
    entrada = pasta_de_entrada()
    modelos = [carregar_modelo(nome, entrada) for nome in TABELA1]
    por_nome = {m["nome"]: m for m in modelos}
    m16 = por_nome["tree3D_Nterm016.vtk"]

    relatorio = io.StringIO()
    with redirect_stdout(relatorio):
        exibir_d1(m16)
        exibir_d2(m16, modelos)
        exibir_d3(m16, modelos)
        exibir_d4(m16, modelos)
        exibir_d5(m16)
        exibir_d6(por_nome["tree3D_Nterm128.vtk"])

    print(relatorio.getvalue())

    with open("resultados_moduloD.txt", "w", encoding="utf-8") as saida:
        saida.write(relatorio.getvalue())
    salvar_arquivos(modelos, m16)


if __name__ == "__main__":
    main()