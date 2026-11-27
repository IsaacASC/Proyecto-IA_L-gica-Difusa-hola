import matplotlib
matplotlib.use("Agg")          # guarda archivos sin abrir ventanas
import matplotlib.pyplot as plt
import numpy as np

from src.difuso import mu_exceso, mu_amplitud
from src.recomendaciones import mu_temperatura_baja
from pathlib import Path
Path("reportes").mkdir(exist_ok=True)

ESTILOS = ["tab:green", "tab:orange", "tab:red"]


def _graficar(ax, xs, funcion, terminos, titulo, xlabel, marcas=()):
    valores = [funcion(x) for x in xs]
    for term, color in zip(terminos, ESTILOS):
        ax.plot(xs, [v[term] for v in valores], label=term,
                color=color, linewidth=2)
    for x, etiqueta in marcas:
        ax.axvline(x, color="gray", linestyle="--", linewidth=0.8)
        ax.text(x, 1.03, etiqueta, ha="center", fontsize=8)
    ax.set_title(titulo, pad=16)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Grado de pertenencia")
    ax.set_ylim(-0.02, 1.15)
    ax.legend(loc="center right")
    ax.grid(alpha=0.3)


def graficar_todo(carpeta="reportes"):
    # Exceso (marcas: C1=0, C6=20, C2=50, C3=80)
    xs = np.linspace(0, 100, 501)
    fig, ax = plt.subplots(figsize=(7, 4))
    _graficar(ax, xs, mu_exceso, ("bajo", "medio", "alto"),
              "Funciones de pertenencia: exceso", "Exceso (%)",
              marcas=[(0, "C1"), (20, "C6"), (50, "C2"), (80, "C3")])
    fig.tight_layout()
    fig.savefig(f"{carpeta}/fp_exceso.png", dpi=150)
    plt.close(fig)

    # Amplitud (marcas: C6=50, C1/C2=60, C3=100)
    xs = np.linspace(0, 180, 721)
    fig, ax = plt.subplots(figsize=(7, 4))
    _graficar(ax, xs, mu_amplitud, ("estrecha", "media", "amplia"),
              "Funciones de pertenencia: amplitud relativa",
              "Amplitud relativa (%)",
              marcas=[(50, "C6"), (60, "C1/C2"), (100, "C3")])
    fig.tight_layout()
    fig.savefig(f"{carpeta}/fp_amplitud.png", dpi=150)
    plt.close(fig)

    # Rampa de temperatura de R1
    xs = np.linspace(16, 28, 241)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(xs, [mu_temperatura_baja(t) for t in xs], linewidth=2,
            color="tab:blue")
    ax.axvline(20, color="gray", linestyle="--", linewidth=0.8)
    ax.axvline(24, color="gray", linestyle="--", linewidth=0.8)
    ax.set_title("R1: grado de 'temperatura baja' del A/C")
    ax.set_xlabel("Ajuste del A/C (°C)")
    ax.set_ylabel("Grado de activación")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"{carpeta}/fp_temperatura_r1.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    graficar_todo()
    print("Gráficas guardadas en reportes/")