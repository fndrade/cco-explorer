from moduloA import consolidada, pasta_de_entrada, processar
import csv
import io
from contextlib import redirect_stdout
from teoria_numeros import (
    preparar_segmentos,
    criar_classes_modulares,
    validar_particao,
    casa_dos_pombos,
    analisar_classes,
    algoritmo_euclides,
    resolver_tcr
)


def exibir_resultados_b0(nome_modelo, dados):
    print("\n" + "=" * 55)
    print(f"MÓDULO B0 - {nome_modelo}")
    print("=" * 55)

    classes = criar_classes_modulares(dados, modulo=7)

    particao_valida = validar_particao(
        classes, dados, modulo=7
    )

    resultados = analisar_classes(classes)

    soma_classes = sum(
        resultado["quantidade"]
        for resultado in resultados.values()
    )

    limite = casa_dos_pombos(len(dados), 7)

    maior_classe = max(
        resultado["quantidade"]
        for resultado in resultados.values()
    )

    print(f"Total de segmentos: {len(dados)}")
    print(f"Partição válida: {particao_valida}")
    print(f"Soma das quantidades das classes: {soma_classes}")
    print(f"A soma confere com o total: {soma_classes == len(dados)}")
    print(f"Limite inferior pela casa dos pombos: {limite}")
    print(f"Tamanho da maior classe: {maior_classe}")
    print(f"O limite foi verificado: {maior_classe >= limite}")

    print("\nResultados por classe:")

    for classe, resultado in resultados.items():
        print(f"\nClasse C{classe}:")
        print(f"  Quantidade: {resultado['quantidade']}")
        print(
            f"  Comprimento médio: "
            f"{resultado['comprimento_medio']:.6f}"
        )
        print(
            f"  Raio médio: "
            f"{resultado['raio_medio']:.6f}"
        )

    return resultados


def exibir_resultados_trilha1(nome_modelo, dados):
    print("\n" + "=" * 55)
    print(f"TRILHA 1 - {nome_modelo}")
    print("=" * 55)

    # Verifica o MDC pelo algoritmo de Euclides.
    mdc = algoritmo_euclides(4, 5)

    # Resolve o sistema pelo Teorema Chinês dos Restos.
    solucao, modulo = resolver_tcr(1, 4, 2, 5)

    print(f"mdc(4, 5) = {mdc}")
    print(
        f"Solução pelo TCR: i = {solucao} (mod {modulo})"
    )

    # Seleção direta pelas duas congruências.
    selecao_direta = [
        segmento for segmento in dados
        if segmento["id"] % 4 == 1
        and segmento["id"] % 5 == 2
    ]

    # Seleção pela solução calculada pelo TCR.
    selecao_tcr = [
        segmento for segmento in dados
        if segmento["id"] % modulo == solucao
    ]

    iguais = selecao_direta == selecao_tcr
    if not iguais:
        raise ValueError("Erro: as seleções direta e pelo TCR são diferentes.")

    print(f"As duas seleções são iguais: {iguais}")

    resultados = analisar_classes({0: selecao_direta})[0]

    print(f"Quantidade de segmentos: {resultados['quantidade']}")
    print(
        f"Comprimento médio: "
        f"{resultados['comprimento_medio']:.6f}"
    )
    print(
        f"Raio médio: "
        f"{resultados['raio_medio']:.6f}"
    )

    return resultados



def processar_modelo(nome_arquivo, entrada):
    print(f"\nProcessando {nome_arquivo}...")

    # Obtém os dados do Módulo A.
    with redirect_stdout(io.StringIO()):
        pontos, segmentos, distancias, pontos_medios = processar(
            nome_arquivo, entrada
        )

    # Mostra as validações do Módulo A e interrompe se alguma falhar.
    confere_tabela1, topologia_ok = consolidada[-1][5:7]
    print(f"Confere com a Tabela 1: {confere_tabela1}")
    print(f"Topologia confere: {topologia_ok}")
    if not (confere_tabela1 and topologia_ok):
        raise ValueError(f"Erro: {nome_arquivo} falhou na validação.")

    # Prepara os dados para o Módulo B.
    dados = preparar_segmentos(segmentos, distancias)

    return dados


def salvar_csv(caminho, cabecalho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8") as saida:
        escritor = csv.writer(saida)
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def main():
    entrada = pasta_de_entrada()
    relatorio = io.StringIO()

    with redirect_stdout(relatorio):
        # B0: análise do modelo Nterm128.
        dados_128 = processar_modelo("tree3D_Nterm128.vtk", entrada)
        classes_128 = exibir_resultados_b0("Nterm128", dados_128)

        # B1: aplicação da Trilha 1 nos modelos Nterm128 e Nterm512.
        trilha_128 = exibir_resultados_trilha1("Nterm128", dados_128)

        dados_512 = processar_modelo("tree3D_Nterm512.vtk", entrada)
        trilha_512 = exibir_resultados_trilha1("Nterm512", dados_512)

    print(relatorio.getvalue(), end="")

    with open("resultados_moduloB.txt", "w", encoding="utf-8") as saida:
        saida.write(relatorio.getvalue())

    colunas = ["quantidade", "comprimento_medio", "raio_medio"]

    salvar_csv(
        "tabela_moduloB_classes.csv",
        ["classe"] + colunas,
        [[j] + [r[c] for c in colunas] for j, r in classes_128.items()],
    )
    salvar_csv(
        "tabela_moduloB_trilha1.csv",
        ["modelo"] + colunas,
        [[nome] + [r[c] for c in colunas]
         for nome, r in (("Nterm128", trilha_128), ("Nterm512", trilha_512))],
    )


if __name__ == "__main__":
    main()