

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ARCHIVO = "control_residuos.csv"
CONTENEDORES = ["Orgánico", "Plástico", "Papel"]
COLORES = {"Orgánico": "green", "Plástico": "blue", "Papel": "gray"}
DIAS_SEMANA = 5          # días de la semana que se simulan
N_SIMULACIONES = 1000    # número de semanas simuladas


def simular(datos, capacidad, dias_entre_vaciados=DIAS_SEMANA, n=N_SIMULACIONES):
    """Devuelve {contenedor: (probabilidad_de_desborde, kg_acumulados)}.

    dias_entre_vaciados: cada cuántos días se vacía el contenedor
    (5 = no se vacía durante la semana).
    """
    est = datos.groupby("contenedor")["kg"].agg(["mean", "std"])

    # Validación: cada contenedor necesita al menos 2 registros
    for cont in CONTENEDORES:
        if cont not in est.index or pd.isna(est.loc[cont, "std"]):
            raise SystemExit(f"Faltan datos: '{cont}' necesita al menos 2 registros.")

    resultados = {}
    for cont in CONTENEDORES:
        media = est.loc[cont, "mean"]
        desv = est.loc[cont, "std"]
        # Cada fila es una semana simulada; cada columna, un día
        diarios = np.random.normal(media, desv, (n, DIAS_SEMANA)).clip(0)
        # Se suman solo los días que pasan entre un vaciado y el siguiente
        acumulado = diarios[:, :dias_entre_vaciados].sum(axis=1)
        resultados[cont] = ((acumulado > capacidad).mean(), acumulado)
    return resultados


def graficar(resultados, capacidad, dias):
    for cont, (_, acumulado) in resultados.items():
        plt.hist(acumulado, bins=30, alpha=0.5,
                 color=COLORES[cont], label=cont)
    plt.axvline(capacidad, color="red", linestyle="--", label="Capacidad")
    plt.title(f"Simulación: kg acumulados entre vaciados ({dias} días)")
    plt.xlabel("Kilogramos acumulados")
    plt.ylabel("Frecuencia")
    plt.legend()
    plt.savefig("simulacion.png", dpi=150)
    plt.show()


def pedir_numero(mensaje, defecto, minimo, maximo):
    """Pide un número por consola; si se presiona Enter usa el valor por defecto."""
    entrada = input(mensaje).strip()
    if not entrada:
        return defecto
    valor = float(entrada.replace(",", "."))
    if not minimo <= valor <= maximo:
        raise SystemExit(f"El valor debe estar entre {minimo} y {maximo}.")
    return valor


if __name__ == "__main__":
    datos = pd.read_csv(ARCHIVO)

    capacidad = pedir_numero("Capacidad del contenedor en kg (Enter = 20): ",
                             20.0, 0.1, 1000)
    dias = int(pedir_numero(
        f"Días entre vaciados, 1 a {DIAS_SEMANA} (Enter = {DIAS_SEMANA}, sin vaciar): ",
        DIAS_SEMANA, 1, DIAS_SEMANA))

    resultados = simular(datos, capacidad, dias)

    print(f"\nSimulación de {N_SIMULACIONES} semanas "
          f"(capacidad = {capacidad} kg, vaciado cada {dias} días)\n")
    for cont, (prob, _) in resultados.items():
        print(f"{cont}: {prob:.1%} de probabilidad de desborde")

    graficar(resultados, capacidad, dias)