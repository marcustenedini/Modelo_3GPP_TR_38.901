import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from channel_params import (
    Parametros_Larga_Escala_UMA,
    Parametros_larga_escala_UMI,
    Parametros_larga_escala_Indoor_Open_Office,
)
from models import BaseStation, UserTerminal
from simulation import Simulacao


def calcular_probabilidade_los(parametros, simulacao):
    if hasattr(parametros, 'calcular_probabilidade_LoS'):
        return float(parametros.calcular_probabilidade_LoS(simulacao))
    if hasattr(parametros, 'LoS'):
        return float(parametros.LoS(simulacao))
    raise AttributeError('Cenario precisa implementar calcular_probabilidade_LoS ou LoS')


def main():
    distancias = np.linspace(1.0, 500.0, 500)

    cenarios = [
        {
            'nome': 'UMA',
            'param_class': Parametros_Larga_Escala_UMA,
            'bs_height': 25.0,
            'ut_height': 1.5,
        },
        {
            'nome': 'UMI',
            'param_class': Parametros_larga_escala_UMI,
            'bs_height': 10.0,
            'ut_height': 1.5,
        },
        {
            'nome': 'Indoor',
            'param_class': Parametros_larga_escala_Indoor_Open_Office,
            'bs_height': 3.0,
            'ut_height': 1.5,
        },
    ]

    fig, ax = plt.subplots(figsize=(10, 6))

    for cenario in cenarios:
        base = BaseStation(altura_baseStation=cenario['bs_height'], x_baseStation=0, y_baseStation=0)
        user = UserTerminal(altura_userTerminal=cenario['ut_height'], x_userTerminal=1.0, y_userTerminal=0.0)
        sim = Simulacao(frequencia_operacao=3e9, baseStation=base, userTerminal=user)
        parametros = cenario['param_class'](sim)

        probabilidades = []
        for d in distancias:
            user.x = float(d)
            user.y = 0.0
            sim.atualizar_distancia_2d()
            probabilidades.append(calcular_probabilidade_los(parametros, sim))

        ax.plot(distancias, probabilidades, linewidth=2, label=cenario['nome'])

    ax.set_title('Probabilidade de LoS', fontsize=14, fontweight='bold')
    ax.set_xlabel('Distancia 2D (m)', fontsize=12)
    ax.set_ylabel('P(LoS)', fontsize=12)
    ax.set_ylim(0.0, 1.05)
    ax.grid(True, linestyle='--', alpha=0.4)
    ax.legend()

    out_dir = os.path.join(os.getcwd(), 'resultados')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'curva_probabilidade_los.png')
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

    print(f'[OK] figura salva em: {out_path}')


if __name__ == '__main__':
    main()
