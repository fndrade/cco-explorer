import vtk
import numpy as np
import math
import csv
import argparse
import os

TABELA1 = {
    "tree3D_Nterm016.vtk": (32, 31, 16, 15),
    "tree3D_Nterm032.vtk": (64, 63, 32, 31),
    "tree3D_Nterm064.vtk": (128, 127, 64, 63),
    "tree3D_Nterm128.vtk": (256, 255, 128, 127),
    "tree3D_Nterm256.vtk": (512, 511, 256, 255),
    "tree3D_Nterm512.vtk": (1024, 1023, 512, 511),
}


# NOVO: uma linha por modelo, para a tabela consolidada
consolidada = []


def pasta_de_entrada():
    """Lê a opção --entrada da linha de comando (pasta dos arquivos VTK)."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", default="dados_modelos3D",
                        help="pasta com os seis arquivos VTK")
    return parser.parse_args().entrada


def processar(nome, entrada="dados_modelos3D"):
    caminho = os.path.join(entrada, nome)
    if not os.path.isfile(caminho):
        raise FileNotFoundError(f"arquivo não encontrado: {caminho}")

    reader = vtk.vtkPolyDataReader()
    reader.SetFileName(caminho)
    reader.Update()
    dados = reader.GetOutput()
    Pontos = []
    for i in range(dados.GetNumberOfPoints()):
        Pontos.append(dados.GetPoint(i))


    linhas = dados.GetLines()

    #vetor que armazena quantas entradas e quantas saidas um ponto p tem
    grauPorPonto = []
    for p in range(dados.GetNumberOfPoints()):
        grauPorPonto.append([p,0,0]) 

    ids = vtk.vtkIdList()
    segmentos = []
    raio_vtk = dados.GetCellData().GetArray("raio")

    assert raio_vtk is not None, "arquivo sem o atributo raio"
    assert raio_vtk.GetNumberOfTuples() == dados.GetNumberOfLines(), "quantidade de raios diferente da de segmentos"

    with open(caminho) as arquivo:
        for texto in arquivo:
            partes = texto.split()
            if partes and partes[0] == "POINTS":
                assert int(partes[1]) == dados.GetNumberOfPoints(), "quantidade de pontos diferente da declarada"
            if partes and partes[0] == "LINES":
                assert int(partes[1]) == dados.GetNumberOfLines(), "quantidade de segmentos diferente da declarada"

    for i in range(dados.GetNumberOfLines()):
        linhas.GetCellAtId(i, ids)
        a = ids.GetId(0)
        b = ids.GetId(1)
        assert 0 <= a < len(Pontos) and 0 <= b < len(Pontos), f"segmento {i} cita ponto inexistente"
        grauPorPonto[a][2]+=1
        grauPorPonto[b][1]+=1
        r = raio_vtk.GetValue(i)
        segmentos.append((i, a, b, r))



    # calculo distancias entre pontos (RESOLU'CAO QUESTAO 2 MODULO A PARTE 1)
    distancias = []
    pontos_medios = []  # NOVO
    for i in range(len(segmentos)):
        d = math.sqrt(vtk.vtkMath.Distance2BetweenPoints(Pontos[segmentos[i][1]], Pontos[segmentos[i][2]]))
        distancias.append((i, segmentos[i][1], segmentos[i][2], d))
        # NOVO: ponto medio do segmento
        M = (np.array(Pontos[segmentos[i][1]]) + np.array(Pontos[segmentos[i][2]])) / 2
        pontos_medios.append(M)
            
    D = np.array(distancias)
    print(D[:, 3])

    #contagem quantas bifurcacoes e terminais e quais pontos representam cada

    bifurcacoes = []
    terminais = []
    entrada = []

    for i, nentram, nsaem in grauPorPonto:
        if grauPorPonto[i][1] == 0 and nsaem > 0:
            entrada.append(i)
        if nentram > 0 and nsaem > 1:
            bifurcacoes.append(i)
        if nentram > 0 and nsaem == 0:
            terminais.append(i)

    print("Entrada:", entrada)
    print("Quantidade de bifurcações:", len(bifurcacoes), "->", bifurcacoes)
    print("Quantidade de terminais:", len(terminais), "->", terminais)

    obtido = (len(Pontos), len(segmentos), len(terminais), len(bifurcacoes))
    print("Confere com a Tabela 1:", obtido == TABELA1[nome], obtido)

    topologia_ok = grauPorPonto[0] == [0, 0, 1]
    for i, nentram, nsaem in grauPorPonto[1:]:
        if nentram != 1 or (nsaem != 0 and nsaem != 2):
            topologia_ok = False
    print("Topologia confere:", topologia_ok)

    consolidada.append([nome, len(Pontos), len(segmentos), len(terminais), len(bifurcacoes),
                        obtido == TABELA1[nome], topologia_ok])

    return Pontos, segmentos, distancias, pontos_medios



if __name__ == "__main__":

    entrada = pasta_de_entrada()
    modelos = {}

    for nome in TABELA1:
        print("\n=====", nome, "=====")
        modelos[nome] = processar(nome, entrada)

    cabecalho = ["arquivo", "pontos", "segmentos", "terminais",
                 "bifurcacoes", "confere_tabela1", "topologia_ok"]

    print()
    for linha in [cabecalho] + consolidada:
        print("{:<22}{:>8}{:>11}{:>11}{:>13}{:>17}{:>14}".format(
            *map(str, linha)
        ))

    with open("tabela_consolidada.csv", "w", newline="") as saida:
        escritor = csv.writer(saida)
        escritor.writerow(cabecalho)
        escritor.writerows(consolidada)

    Pontos, segmentos, distancias, pontos_medios = modelos["tree3D_Nterm016.vtk"]

    with open("segmentos_Nterm016.csv", "w", newline="") as saida:
        escritor = csv.writer(saida)
        escritor.writerow(["id", "u", "v", "raio", "comprimento", "xm", "ym", "zm"])

        for i, a, b, r in segmentos:
            escritor.writerow([
                i, a, b, r, distancias[i][3], *pontos_medios[i]
            ])