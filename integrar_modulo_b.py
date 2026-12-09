
from moduloA import processar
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



def processar_modelo(nome_arquivo):
    print(f"\nProcessando {nome_arquivo}...")

    # Obtém os dados do Módulo A.
    with redirect_stdout(io.StringIO()):
        pontos, segmentos, distancias, pontos_medios = processar(
            nome_arquivo
    )
    # Prepara os dados para o Módulo B.
    dados = preparar_segmentos(segmentos, distancias)

    return dados


if __name__ == "__main__":

    # B0: análise do modelo Nterm128.
    dados_128 = processar_modelo("tree3D_Nterm128.vtk")
    exibir_resultados_b0("Nterm128", dados_128)

    # B1: aplicação da Trilha 1 nos modelos Nterm128 e Nterm512.
    exibir_resultados_trilha1("Nterm128", dados_128)

    dados_512 = processar_modelo("tree3D_Nterm512.vtk")
    exibir_resultados_trilha1("Nterm512", dados_512)
