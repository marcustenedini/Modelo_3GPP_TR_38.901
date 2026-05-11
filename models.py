import numpy as np


class BaseStation:
    def __init__(self, altura_baseStation, x_baseStation=0, y_baseStation=0):
        self._altura_baseStation = altura_baseStation
        self.x_baseStation = x_baseStation
        self.y_baseStation = y_baseStation

    @property
    def x(self):
        return self.x_baseStation

    @x.setter
    def x(self, valor):
        self.x_baseStation = valor

    @property
    def y(self):
        return self.y_baseStation

    @y.setter
    def y(self, valor):
        self.y_baseStation = valor

    @property
    def altura(self):
        return self._altura_baseStation

    @altura.setter
    def altura(self, altura):
        self.altura_baseStation = altura

    @property
    def altura_baseStation(self):
        return self._altura_baseStation

    @altura_baseStation.setter
    def altura_baseStation(self, altura):
        if altura <= 0:
            print("Erro: A altura da Base Station deve ser maior que zero!")
        else:
            self._altura_baseStation = altura

    def __str__(self):
        return (
            f"BaseStation[Altura: {self.altura_baseStation}m | Posição: ({self.x_baseStation}, {self.y_baseStation})]"
        )

#setar velocidade e direção
class UserTerminal:
    def __init__(self, altura_userTerminal, x_userTerminal=0, y_userTerminal=0,velocidade_m_s=0):
        self._altura_userTerminal = altura_userTerminal
        self.x_userTerminal = x_userTerminal
        self.y_userTerminal = y_userTerminal
        self.vrx = np.array([0.0, 0.0, 0.0])
        self.velocidade_m_s = velocidade_m_s

    @property
    def x(self):
        return self.x_userTerminal

    @x.setter
    def x(self, valor):
        self.x_userTerminal = valor

    @property
    def y(self):
        return self.y_userTerminal

    @y.setter
    def y(self, valor):
        self.y_userTerminal = valor

    @property
    def altura(self):
        return self._altura_userTerminal

    @altura.setter
    def altura(self, altura):
        self.altura_userTerminal = altura

    @property
    def altura_userTerminal(self):
        return self._altura_userTerminal

    @altura_userTerminal.setter
    def altura_userTerminal(self, altura):
        if altura <= 0:
            print("Erro: A altura do user Terminal deve ser maior que zero!")
        else:
            self._altura_userTerminal = altura

    def definir_direcao_por_angulo(self, angulo_graus):
        angulo_rad = np.radians(angulo_graus)
        self.vrx = np.array([np.cos(angulo_rad), np.sin(angulo_rad), 0.0])
        print(f"Nova direção (Unitário): {self.vrx}")

    def definir_direcao_aleatoria(self):
        angulo_graus = float(np.random.uniform(0.0, 360.0))
        self.definir_direcao_por_angulo(angulo_graus)
        return angulo_graus

    def __str__(self):
        return (
            f"UserTerminal[Altura: {self.altura_userTerminal}m | Posição: ({self.x_userTerminal}, {self.y_userTerminal}) | vetor direção: eixo x:({self.vrx[0]}), eixo y: ({self.vrx[1]})]"
        )
