def criar_classes_modulares(segmentos, modulo=7):
    """
    Agrupa os segmentos em classes de congruência.
    """

    if modulo <= 0:
        raise ValueError("O módulo deve ser positivo.")

    classes = {}

    for j in range(modulo):
        classes[j] = []

    for segmento in segmentos:
        identificador = segmento["id"]
        resto = identificador % modulo
        classes[resto].append(segmento)

    return classes


def validar_particao(classes, segmentos, modulo=7):
    """
    Verifica se as classes formam uma partição válida.
    """

    if set(classes.keys()) != set(range(modulo)):
        return False

    identificadores = []

    for classe, lista_segmentos in classes.items():
        for segmento in lista_segmentos:
            identificador = segmento["id"]

            if identificador % modulo != classe:
                return False

            identificadores.append(identificador)

    if len(identificadores) != len(set(identificadores)):
        return False

    identificadores_originais = [
        segmento["id"] for segmento in segmentos
    ]

    return sorted(identificadores) == sorted(identificadores_originais)


def casa_dos_pombos(total_segmentos, numero_classes):
    """
    Calcula o limite inferior da classe mais numerosa.
    """

    if total_segmentos < 0:
        raise ValueError("O total de segmentos não pode ser negativo.")

    if numero_classes <= 0:
        raise ValueError("O número de classes deve ser positivo.")

    # Calcula o teto da divisão usando apenas inteiros.
    limite = (total_segmentos + numero_classes - 1) // numero_classes

    return limite


def analisar_classes(classes):
    """
    Calcula quantidade, comprimento médio e raio médio
    dos segmentos de cada classe.
    """

    resultados = {}

    for classe, segmentos in classes.items():

        quantidade = len(segmentos)

        if quantidade == 0:
            comprimento_medio = 0
            raio_medio = 0

        else:
            soma_comprimentos = sum(
                segmento["comprimento"] for segmento in segmentos
            )

            soma_raios = sum(
                segmento["raio"] for segmento in segmentos
            )

            comprimento_medio = soma_comprimentos / quantidade
            raio_medio = soma_raios / quantidade

        resultados[classe] = {
            "quantidade": quantidade,
            "comprimento_medio": comprimento_medio,
            "raio_medio": raio_medio
        }

    return resultados
