

def preparar_segmentos(segmentos, distancias):
    """
    Organiza os dados recebidos do Módulo A
    em dicionários utilizados pelo Módulo B.
    """

    if len(segmentos) != len(distancias):
        raise ValueError(
            "A quantidade de segmentos e distâncias é diferente."
        )

    dados = []

    for segmento, distancia in zip(segmentos, distancias):
        identificador, a, b, raio = segmento
        id_distancia, ponto_a, ponto_b, comprimento = distancia

        if identificador != id_distancia:
            raise ValueError(
                f"Identificadores incompatíveis: "
                f"{identificador} e {id_distancia}."
            )

        dados.append({
            "id": identificador,
            "comprimento": comprimento,
            "raio": raio
        })

    return dados



def criar_classes_modulares(segmentos, modulo=7):
    """
    Agrupa os segmentos em classes de congruência.
    """

    if modulo <= 0:
        raise ValueError("O módulo deve ser positivo.")

    classes = {j: [] for j in range(modulo)}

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

    return (total_segmentos + numero_classes - 1) // numero_classes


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
            comprimento_medio = sum(
                s["comprimento"] for s in segmentos
            ) / quantidade

            raio_medio = sum(
                s["raio"] for s in segmentos
            ) / quantidade

        resultados[classe] = {
            "quantidade": quantidade,
            "comprimento_medio": comprimento_medio,
            "raio_medio": raio_medio
        }

    return resultados


def algoritmo_euclides(a, b):
    """Calcula o MDC usando o algoritmo de Euclides."""
    a = abs(a)
    b = abs(b)

    while b != 0:
        resto = a % b
        a = b
        b = resto

    return a


def euclides_estendido(a, b):
    """Retorna MDC(a, b) e os coeficientes x e y de Bezout."""
    if b == 0:
        return a, 1, 0

    mdc, x1, y1 = euclides_estendido(b, a % b)

    x = y1
    y = x1 - (a // b) * y1

    return mdc, x, y


def inverso_modular(a, modulo):
    """Calcula o inverso modular de a."""
    mdc, x, y = euclides_estendido(a, modulo)

    if mdc != 1:
        raise ValueError("O inverso modular não existe.")

    return x % modulo


def resolver_tcr(a, m, b, n):
    """Resolve duas congruências pelo Teorema Chinês dos Restos."""
    if m <= 0 or n <= 0:
        raise ValueError("Os módulos devem ser positivos.")

    mdc = algoritmo_euclides(m, n)

    if mdc != 1:
        raise ValueError("Os módulos precisam ser coprimos.")

    # Calcula o inverso de m módulo n.
    inverso = inverso_modular(m, n)

    # Calcula a solução do sistema.
    k = ((b - a) * inverso) % n
    solucao = (a + m * k) % (m * n)

    return solucao, m * n
