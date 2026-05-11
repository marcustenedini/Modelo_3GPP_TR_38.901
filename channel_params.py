import numpy as np


class Parametros_Larga_Escala_UMA:
    def __init__(self, simulacao):
        self.simulacao = simulacao
        self.distancia_2d = simulacao.distancia_2d
         
    def c_hut(self, simulacao):
        altura = simulacao.userTerminal.altura
        if altura <= 13:
            return 0
        if altura <= 23:
            return ((altura - 13) / 10) ** 1.5
        return ((23 - 13) / 10) ** 1.5

    def calcular_probabilidade_LoS(self, simulacao):
        distancia = simulacao.distancia_2d
        if distancia is None:
            raise ValueError(
                "BaseStation e UserTerminal devem estar definidos para calcular distancia_2d"
            )
        if distancia <= 18:
            return 1
        termo_1 = (18 / distancia) + (np.exp(-distancia / 63) * (1 - (18 / distancia)))
        termo_2 = 1 + (
            self.c_hut(simulacao) * (5 / 4) * ((distancia / 100) ** 3) * np.exp(-distancia / 150)
        )
        return termo_1 * termo_2

    def calcular_LoS(self):
        prob_los = self.calcular_probabilidade_LoS(self.simulacao)
        return np.random.random() < prob_los

    def espalhamento_atraso(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = -6.955 - 0.0963 * np.log10(fc)
            desvio_padrao = 0.66
        else:
            media = -6.28 - 0.204 * np.log10(fc)
            desvio_padrao = 0.39
        return media, desvio_padrao

    def espalhamento_azimutal_saida(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = 1.06 + 0.1114 * np.log10(fc)
            desvio_padrao = 0.28
        else:
            media = 1.5 - 0.1144 * np.log10(fc)
            desvio_padrao = 0.28
        return media, desvio_padrao

    def espalhamento_azimutal_entrada(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = 1.81
            desvio_padrao = 0.20
        else:
            media = 2.08 - 0.27 * np.log10(fc)
            desvio_padrao = 0.11
        return media, desvio_padrao

    def espalhamento_elevacao_chegada(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = 0.95
            desvio_padrao = 0.16
        else:
            media = (-0.3236 * np.log10(fc)) + 1.512
            desvio_padrao = 0.16
        return media, desvio_padrao

    def fator_rice(self, LoS):
        if LoS:
            return 9, 3.5
        return None, None

    def espalhamento_elevacao_saida(self, LoS):
        h_ut = self.simulacao.userTerminal.altura
        termo_base = (-2.1 * (self.distancia_2d / 1000)) - (0.01 * (h_ut - 1.5))
        if LoS:
            media = max(-0.5, termo_base + 0.75)
            desvio_padrao = 0.40
        else:
            media = max(-0.5, termo_base + 0.90)
            desvio_padrao = 0.49
        return media, desvio_padrao
    
    def limitar_espalhamento_azimutal(self,angulo_deg):
        return min(angulo_deg,104)

    def limitar_espalhamento_elevacao(self,angulo_deg):
        return min(angulo_deg,52)
    
    
    def fator_proporcionalidade(self,LoS):
        if LoS:
            return 2.5
        return 2.3
    
    
    def cluster(self,LoS):
        if LoS:
            return 12
        return 20
    
    
    def shadow_fading(self,LoS):
        if LoS:
            return 0,4
        return 0,6


class Parametros_larga_escala_UMI:
    def __init__(self, simulacao):
        self.simulacao = simulacao
        self.frequencia_GHz = simulacao.frequencia_operacao / 1e9

    def calcular_probabilidade_LoS(self, simulacao):
        distancia = simulacao.distancia_2d
        if distancia is None:
            raise ValueError(
                "BaseStation e UserTerminal devem estar definidos para calcular distancia_2d"
            )
        if distancia <= 18:
            return 1
        termo_1 = (18 / distancia) + (np.exp(-distancia / 36) * (1 - (18 / distancia)))
        return termo_1

    def calcular_LoS(self):
        prob_los = self.calcular_probabilidade_LoS(self.simulacao)
        return np.random.random() < prob_los

    def espalhamento_atraso(self, LoS):
        if LoS:
            media = (-0.24 * np.log10(1 + self.frequencia_GHz)) - 7.14
            desvio_padrao = 0.38
        else:
            media = (-0.24 * np.log10(1 + self.frequencia_GHz)) - 6.83
            desvio_padrao = (0.16 * np.log10(1 + self.frequencia_GHz)) + 0.28
        return media, desvio_padrao

    def espalhamento_azimutal_saida(self, LoS):
        if LoS:
            media = (-0.05 * np.log10(1 + self.frequencia_GHz)) + 1.21
            desvio_padrao = 0.41
        else:
            media = (-0.23 * np.log10(1 + self.frequencia_GHz)) + 1.53
            desvio_padrao = (0.11 * np.log10(1 + self.frequencia_GHz)) + 0.33
        return media, desvio_padrao

    def espalhamento_azimutal_entrada(self, LoS):
        if LoS:
            media = (-0.08 * np.log10(1 + self.frequencia_GHz)) + 1.73
            desvio_padrao = (0.014 * np.log10(1 + self.frequencia_GHz)) + 0.28
        else:
            media = (-0.08 * np.log10(1 + self.frequencia_GHz)) + 1.81
            desvio_padrao = (0.05 * np.log10(1 + self.frequencia_GHz)) + 0.3
        return media, desvio_padrao

    def espalhamento_elevacao_chegada(self, LoS):
        if LoS:
            media = (-0.1 * np.log10(1 + self.frequencia_GHz)) + 0.73
            desvio_padrao = (-0.04 * np.log10(1 + self.frequencia_GHz)) + 0.34
        else:
            media = (-0.04 * np.log10(1 + self.frequencia_GHz)) + 0.92
            desvio_padrao = (-0.07 * np.log10(1 + self.frequencia_GHz)) + 0.41
        return media, desvio_padrao

    def espalhamento_elevacao_saida(self, LoS):
        d2d = self.simulacao.distancia_2d
        h_ut = self.simulacao.userTerminal.altura
        h_bs = self.simulacao.baseStation.altura
        if LoS:
            termo = (-14.8 * (d2d / 1000)) + (0.01 * abs(h_ut - h_bs)) + 0.83
            media = max(-0.21, termo)
        else:
            termo = (-3.1 * (d2d / 1000)) + (0.01 * max(h_ut - h_bs, 0)) + 0.2
            media = max(-0.5, termo)
        desvio_padrao = 0.35
        return media, desvio_padrao

    def fator_rice(self, LoS):
        if LoS:
            media = 9
            desvio_padrao = 5
            return media, desvio_padrao
        return None, None
    
    def limitar_espalhamento_azimutal(self,angulo_deg):
        return min(angulo_deg,104)

    def limitar_espalhamento_elevacao(self,angulo_deg):
        return min(angulo_deg,52)
    

    def fator_proporcionalidade(self,LoS):
        if LoS:
            return 3
        return 2.1

    
    def cluster(self,LoS):
        if LoS:
            return 12
        return 19

    
    def shadow_fading(self,LoS):
        if LoS:
            return 0,4
        return 0,7.82

class Parametros_larga_escala_Indoor_Open_Office:
    def __init__(self, simulacao):
        self.simulacao = simulacao

    def LoS(self, simulacao):
        distancia = simulacao.distancia_2d
        if distancia is None:
            raise ValueError(
                "BaseStation e UserTerminal devem estar definidos para calcular distancia_2d"
            )
        if distancia <= 5:
            return 1
        if distancia <= 49:
            return np.exp(-(distancia - 5) / 70.8)
        termo_1 = np.exp(-distancia - 49 / 211.7) * 0.54
        return termo_1

    def calcular_LoS(self):
        prob_los = self.LoS(self.simulacao)
        return np.random.random() < prob_los

    def espalhamento_atraso(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = (-0.01 * np.log10(1 + fc)) - 7.692
            desvio_padrao = 0.18
        else:
            media = (-0.28 * np.log10(1 + fc)) - 7.173
            desvio_padrao = (0.10 * np.log10(1 + fc)) + 0.055
        return media, desvio_padrao

    def espalhamento_azimutal_saida(self, LoS):
        if LoS:
            media = 1.60
            desvio_padrao = 0.18
        else:
            media = 1.62
            desvio_padrao = 0.25
        return media, desvio_padrao

    def espalhamento_azimutal_entrada(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = (-0.19 * np.log10(1 + fc)) + 1.781
            desvio_padrao = (0.12 * np.log10(1 + fc)) + 0.119
        else:
            media = (-0.11 * np.log10(1 + fc)) + 1.863
            desvio_padrao = (0.12 * np.log10(1 + fc)) + 0.059
        return media, desvio_padrao

    def espalhamento_elevacao_chegada(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = (-0.26 * np.log10(1 + fc)) + 1.44
            desvio_padrao = (-0.04 * np.log10(1 + fc)) + 0.264
        else:
            media = (-0.15 * np.log10(1 + fc)) + 1.387
            desvio_padrao = (-0.09 * np.log10(1 + fc)) + 0.746
        return media, desvio_padrao

    def espalhamento_elevacao_saida(self, LoS):
        fc = self.simulacao.frequencia_operacao / 1e9
        if LoS:
            media = (-1.43 * np.log10(1 + fc)) + 2.228
            desvio_padrao = (0.13 * np.log10(1 + fc)) + 0.30
        else:
            media = 1.08
            desvio_padrao = 0.36
        return media, desvio_padrao

    def fator_rice(self, LoS):
        if LoS:
            return 7, 4
        return None, None
    
    def fator_proporcionalidade(self,LoS):
        if LoS:
            return 3.6
        return 3
    
    def cluster(self,LoS):
        if LoS:
            return 20
        return 20
    
    def shadow_fading(self,LoS):
        if LoS:
            return 0,3
        return 0,8.03
        


