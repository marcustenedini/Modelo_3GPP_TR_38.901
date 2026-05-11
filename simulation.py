import numpy as np
from scipy.interpolate import interp1d


class Simulacao:
    def __init__(self, frequencia_operacao=3e9, baseStation=None, userTerminal=None):
        self.frequencia_operacao = frequencia_operacao
        self.velocidade_da_luz = 3e8
        self.baseStation = baseStation
        self.userTerminal = userTerminal
        self.distancia_2d = None
        self.atualizar_distancia_2d()

    def __str__(self):
        az_saida = "N/A"
        az_entrada = "N/A"
        el_saida = "N/A"
        el_entrada = "N/A"

        if self.baseStation is not None and self.userTerminal is not None:
            az_saida, az_entrada = self.angulos_azimute_saida_chegada(
                self.baseStation, self.userTerminal
            )
            el_saida, el_entrada = self.angulos_elevacao_saida_chegada(
                self.baseStation, self.userTerminal
            )

        return (
            "Simulacao[frequencia_operacao={freq} Hz | velocidade_da_luz={c} m/s"
            " | azimute_saida={az_out} deg | azimute_entrada={az_in} deg"
            " | elevacao_saida={el_out} deg | elevacao_entrada={el_in} deg]"
        ).format(
            freq=self.frequencia_operacao,
            c=self.velocidade_da_luz,
            az_out=az_saida,
            az_in=az_entrada,
            el_out=el_saida,
            el_in=el_entrada,
        )

    def distancia_eixo_x(self, origem, destino):
        dx = destino.x - origem.x
        return dx

    def distancia_eixo_y(self, origem, destino):
        dy = destino.y - origem.y
        return dy

    def distancia_eixo_z(self, origem, destino):
        dz = destino.altura - origem.altura
        return dz

    def atualizar_distancia_2d(self):
        if self.baseStation is None or self.userTerminal is None:
            self.distancia_2d = None
        else:
            self.distancia_2d = self.calcular_distancia_2d(
                self.baseStation, self.userTerminal
            )
        return self.distancia_2d

    def calcular_distancia_2d(self, baseStation, userTerminal):
        dx = self.distancia_eixo_x(baseStation, userTerminal)
        dy = self.distancia_eixo_y(baseStation, userTerminal)
        distancia_2d = np.sqrt(dx**2 + dy**2)
        return distancia_2d

    def calcular_angulo_azimute(self, origem, destino):
        dx = self.distancia_eixo_x(origem, destino)
        dy = self.distancia_eixo_y(origem, destino)
        dz = self.distancia_eixo_z(origem, destino)
        azimute_rad = np.arctan2(dy, dx)
        azimute_graus = np.degrees(azimute_rad)
        return azimute_graus

    def calcular_angulo_elevacao(self, origem, destino):
        dz = self.distancia_eixo_z(origem, destino)
        distancia_2d = self.calcular_distancia_2d(origem, destino)
        elevacao_rad = np.arctan2(dz, distancia_2d)
        elevacao_graus = np.degrees(elevacao_rad)
        return elevacao_graus

    def angulos_azimute_saida_chegada(self, baseStation, userTerminal):
        azimute_radianos_saida = self.calcular_angulo_azimute(baseStation, userTerminal)
        azimute_radianos_chegada = self.calcular_angulo_azimute(userTerminal, baseStation)
        return azimute_radianos_saida, azimute_radianos_chegada

    def angulos_elevacao_saida_chegada(self, baseStation, userTerminal):
        elevacao_radianos_saida = self.calcular_angulo_elevacao(baseStation, userTerminal)
        elevacao_radianos_chegada = self.calcular_angulo_elevacao(userTerminal, baseStation)
        return elevacao_radianos_saida, elevacao_radianos_chegada

    def obter_potencias(self, N, K, sigma_fading, LoS, r_tal, sigma_tal, rng=None):
        return self.potencia_multipercursos(N, K, sigma_fading, LoS, r_tal, sigma_tal, rng=rng)

    def gerar_angulos_azimute_chegada(self, N, LoS, espalhamento_azimutal_chegada, alfa_n_2):
        return self.direcoes_chegada_azimutal(N, LoS, espalhamento_azimutal_chegada, alfa_n_2)

    def gerar_angulos_elevacao_chegada(self, N, LoS, espalhamento_elevacao_chegada, alfa_n_2):
        return self.direcoes_chegada_elevacao(N, LoS, espalhamento_elevacao_chegada, alfa_n_2)

    def calcular_espalhamento_angular_rms(self, angulos, potencias):
        angulos = np.asarray(angulos, dtype=float)
        potencias = np.asarray(potencias, dtype=float)

        if angulos.shape != potencias.shape:
            raise ValueError("angulos e potencias devem ter o mesmo tamanho")

        soma_potencias = np.sum(potencias)
        if soma_potencias <= 0:
            raise ValueError("a soma das potencias deve ser positiva")

        usa_graus = np.max(np.abs(angulos)) > (2 * np.pi + 1e-6)
        angulos_rad = np.radians(angulos) if usa_graus else angulos

        seno_medio = np.sum(potencias * np.sin(angulos_rad)) / soma_potencias
        cosseno_medio = np.sum(potencias * np.cos(angulos_rad)) / soma_potencias
        angulo_medio = np.arctan2(seno_medio, cosseno_medio)

        diferencas = np.angle(np.exp(1j * (angulos_rad - angulo_medio)))
        espalhamento_rad = np.sqrt(np.sum(potencias * diferencas**2) / soma_potencias)

        return np.degrees(espalhamento_rad) if usa_graus else espalhamento_rad

    def calcular_variaveis_canal(self, cenario, los=None):
        if los is None:
            if hasattr(cenario, "calcular_LoS"):
                los = cenario.calcular_LoS()
            elif hasattr(cenario, "LoS"):
                prob_los = cenario.LoS(self)
                los = np.random.random() < prob_los
            else:
                raise AttributeError("Cenario deve implementar calcular_LoS ou LoS")

        atraso = getattr(cenario, "espalhamento_atraso", None)
        az_saida = getattr(cenario, "espalhamento_azimutal_saida", None)
        az_entrada = getattr(cenario, "espalhamento_azimutal_entrada", None)
        el_saida = getattr(cenario, "espalhamento_elevacao_saida", None)
        # accept both spellings used across scenarios
        el_chegada = getattr(
            cenario,
            "espalhamento_elevacao_chegada",None)
        rice = getattr(cenario, "fator_rice", None)
        shadow = getattr(cenario, "shadow_fading", None)
        return {
            "LoS": los,
            "espalhamento_atraso": atraso(los) if atraso else None,
            "espalhamento_azimutal_saida": az_saida(los) if az_saida else None,
            "espalhamento_azimutal_entrada": az_entrada(los) if az_entrada else None,
            "espalhamento_elevacao_saida": el_saida(los) if el_saida else None,
            "espalhamento_elevacao_chegada": el_chegada(los) if el_chegada else None,
            "fator_rice": rice(los) if rice else None,
            "shadow_fading": shadow(los) if shadow else None,
        }

    def gerar_variaveis_canal(self, cenario, los=None, rng=None):
        resultados = self.calcular_variaveis_canal(cenario, los=los)
        rng = rng or np.random

        def amostrar(valor):
            if valor is None:
                return None
            media, desvio_padrao = valor
            if media is None or desvio_padrao is None:
                return None
            amostra_lg = rng.normal(loc=media, scale=desvio_padrao)
            return 10 ** amostra_lg


        def amostrar_fator_rice_linear(valor):
            if valor is None:
                return None
            media_db, desvio_padrao_db = valor
            if media_db is None or desvio_padrao_db is None:
                return None
            k_db = rng.normal(loc=media_db, scale=desvio_padrao_db)
            return 10 ** (k_db / 10)

        limit_az = getattr(cenario, "limitar_espalhamento_azimutal", None)
        limit_el = getattr(cenario, "limitar_espalhamento_elevacao", None)

        az_saida = amostrar(resultados["espalhamento_azimutal_saida"])
        if limit_az and az_saida is not None:
            az_saida = limit_az(az_saida)

        az_entrada = amostrar(resultados["espalhamento_azimutal_entrada"])
        if limit_az and az_entrada is not None:
            az_entrada = limit_az(az_entrada)

        el_saida = amostrar(resultados["espalhamento_elevacao_saida"])
        if limit_el and el_saida is not None:
            el_saida = limit_el(el_saida)

        # corrected key name to match calcular_variaveis_canal
        el_chegada = amostrar(resultados["espalhamento_elevacao_chegada"])
        if limit_el and el_chegada is not None:
            el_chegada = limit_el(el_chegada)

        return {
            "LoS": resultados["LoS"],
            "espalhamento_atraso": amostrar(resultados["espalhamento_atraso"]),
            "espalhamento_azimutal_saida": az_saida,
            "espalhamento_azimutal_entrada": az_entrada,
            "espalhamento_elevacao_saida": el_saida,
            # corrected key name (elevacao)
            "espalhamento_elevacao_chegada": el_chegada,
            "fator_rice": amostrar_fator_rice_linear(resultados["fator_rice"]),
            "shadow_fading_sigma_db": resultados["shadow_fading"][1] if resultados["shadow_fading"] else None,
        }
    
    def distribuicao_exponencial_atrasos(self,r_tal,sigma_tal,N,rng=None):
        rng = rng or np.random.default_rng()

        media_tal=r_tal*sigma_tal
        
        tau_duas_linhas = rng.exponential(scale=media_tal, size=N)
        tau_uma_linha = tau_duas_linhas - np.min(tau_duas_linhas)
        tau_n = np.sort(tau_uma_linha)
        return tau_n
    
    def potencia_multipercursos(self,N,K,sigma_fading,LoS,r_tal,sigma_tal,rng=None):
        rng = rng or np.random.default_rng()

        if sigma_fading is None:
            sigma_fading = 0.0
        En = rng.normal(loc=0.0, scale=float(sigma_fading), size=N)
        tau_n = self.distribuicao_exponencial_atrasos(r_tal, sigma_tal, N, rng=rng)
        # use correct exponential decay from Eq.(2)
        termo_1 = (r_tal - 1) / (r_tal * sigma_tal)
        alfa_n_chapeu_2 = np.exp(-tau_n * termo_1) * 10 ** (-En / 10)
        
        
        ganho_c=np.sum(alfa_n_chapeu_2)
        if LoS:
            ganho_c=np.sum(alfa_n_chapeu_2[1:])
            alfa_n_2 = (1 / (K + 1)) * (alfa_n_chapeu_2 / ganho_c)
            alfa_1=K/(K+1)
            alfa_n_2[0]=alfa_1
            return alfa_n_2
        alfa_n_2= alfa_n_chapeu_2/ganho_c
        return alfa_n_2

    def direcoes_chegada_azimutal(self,N,LoS,espalhamento_azimutal_chegada,alfa_n_2):
        
        termo_1=np.sqrt(-np.log(alfa_n_2/max(alfa_n_2)))
        phi_n_duas_linhas=1.42*espalhamento_azimutal_chegada*termo_1
        # use numpy choice over {-1, 1}
        un = np.random.choice([-1, 1], size=N)
        # use numpy random normal
        yn = np.random.normal(loc=0, scale=espalhamento_azimutal_chegada / 7, size=N)
        # LoS azimuth from geometry (arrival angle)
        _, phi_linha_los = self.angulos_azimute_saida_chegada(self.baseStation, self.userTerminal)
        phi_n_linha = un * phi_n_duas_linhas + yn + phi_linha_los
        if LoS:
            phi_n_linha[0] = phi_linha_los
        return phi_n_linha
    
    def direcoes_chegada_elevacao(self,N,LoS,espalhamento_elevacao_chegada,alfa_n_2):
        
        theta_n_duas_linhas=-espalhamento_elevacao_chegada*np.log(alfa_n_2/max(alfa_n_2))
        # use numpy choice over {-1, 1}
        un = np.random.choice([-1, 1], size=N)
        # use numpy random normal
        yn = np.random.normal(loc=0, scale=espalhamento_elevacao_chegada / 7, size=N)
        # LoS elevation from geometry (arrival angle)
        _, theta_n_linha_los = self.angulos_elevacao_saida_chegada(self.baseStation, self.userTerminal)
        theta_n_linha = un * theta_n_duas_linhas + yn + theta_n_linha_los
        if LoS:
            theta_n_linha[0] = theta_n_linha_los
        return theta_n_linha
        
    def direcoes_chegada(self,direcoes_chegada_azimutal,direcoes_chegada_elevacao):
        # convert input angles from degrees to radians for trig
        phi_rad = np.radians(direcoes_chegada_azimutal)
        theta_rad = np.radians(direcoes_chegada_elevacao)
        r_n = np.column_stack(
            (
                np.cos(phi_rad) * np.sin(theta_rad),
                np.sin(phi_rad) * np.sin(theta_rad),
                np.cos(theta_rad),
            )
        )
        return r_n

    def desvio_dopler(self,vrx,rn,fc,c):
        """
        Calcula o deslocamento Doppler para cada caminho.
        
        Parâmetros:
        -----------
        vrx : ndarray, shape (3,)
            Vetor velocidade do terminal receptor
        rn : ndarray, shape (N, 3)
            Vetores de direção para cada caminho
        fc : float
            Frequência portadora
        c : float
            Velocidade da luz
            
        Retorna:
        --------
        vn : ndarray, shape (N,)
            Deslocamento Doppler para cada caminho
        """
        lambda_ = c / fc
        # Calcular produto interno entre vrx e cada linha de rn
        # vrx: (3,), rn: (N, 3) -> resultado: (N,)
        prod_interno = np.dot(rn, vrx)  # Shape (N,)
        # Deslocamento Doppler: vn = (vrx · rn) / lambda_
        vn = prod_interno / lambda_
        return vn

    def calcular_desvios_doppler(self, vrx=None, rn=None, fc=None):
        """
        Wrapper que calcula os desvios Doppler em Hz. Mantém compatibilidade
        com a interface pedida no roteiro.
        """
        if rn is None:
            raise ValueError("rn (vetores de direção) deve ser fornecido")
        if vrx is None:
            vrx = getattr(self.userTerminal, 'vrx', None)
            if vrx is None:
                raise ValueError("vrx (vetor de velocidade) não fornecido e não encontrado em userTerminal")
        if fc is None:
            fc = self.frequencia_operacao
        return self.desvio_dopler(vrx=vrx, rn=rn, fc=fc, c=self.velocidade_da_luz)

    def calcular_autocorrelacao_canal(self, delta_f_array, delta_t_array, alfa_n_2, tau_n, nu_n):
        """Calcula |rho_TT(kappa; sigma)| normalizado (Eq. 13).

        rho_TT(kappa; sigma) = (1/Omega_c) * sum alpha_n^2 * exp(-j2pi tau_n kappa)
                               * exp(j2pi nu_n sigma)
        """
        delta_f = np.asarray(delta_f_array, dtype=float).ravel()
        delta_t = np.asarray(delta_t_array, dtype=float).ravel()
        alfa_n_2 = np.asarray(alfa_n_2, dtype=float).ravel()
        tau_n = np.asarray(tau_n, dtype=float).ravel()
        nu_n = np.asarray(nu_n, dtype=float).ravel()

        if delta_f.shape != delta_t.shape:
            raise ValueError("delta_f_array e delta_t_array devem ter o mesmo tamanho")
        if alfa_n_2.size != tau_n.size or alfa_n_2.size != nu_n.size:
            raise ValueError("alfa_n_2, tau_n e nu_n devem ter o mesmo tamanho")

        omega_c = np.sum(alfa_n_2)
        if omega_c <= 0:
            raise ValueError("a soma das potencias deve ser positiva")

        fase = (-2j * np.pi * delta_f[:, None] * tau_n[None, :]) + (2j * np.pi * delta_t[:, None] * nu_n[None, :])
        resposta = np.exp(fase) @ alfa_n_2
        return np.abs(resposta) / omega_c

    def calcular_autocorrelacao_frequencia(self, delta_f_array, alfa_n_2, tau_n):
        """Calcula |R_f(Delta f)| normalizado via rho_TT(kappa; sigma) com sigma=0."""
        delta_f = np.asarray(delta_f_array, dtype=float).ravel()
        delta_t = np.zeros_like(delta_f)
        nu_n = np.zeros_like(np.asarray(alfa_n_2, dtype=float).ravel())
        return self.calcular_autocorrelacao_canal(delta_f, delta_t, alfa_n_2, tau_n, nu_n)

    def calcular_autocorrelacao_tempo(self, delta_t_array, alfa_n_2, nu_n):
        """Calcula |R_t(Delta t)| normalizado via rho_TT(kappa; sigma) com kappa=0."""
        delta_t = np.asarray(delta_t_array, dtype=float).ravel()
        delta_f = np.zeros_like(delta_t)
        tau_n = np.zeros_like(np.asarray(alfa_n_2, dtype=float).ravel())
        return self.calcular_autocorrelacao_canal(delta_f, delta_t, alfa_n_2, tau_n, nu_n)
    
    def calcular_fases_multipercurso(self, vn, fc, tau_n, t):

        # Fase Inicial de cada eco
        phi_chapeu = 2 * np.pi * (fc + vn) * tau_n
        
        # Fase girada pelo tempo atual 't'
        phi_n = phi_chapeu - (2 * np.pi * vn * t)
        
        return phi_n
    
    def gerar_pulso_transmitido(self, delta_t):
        """
        Gera o pulso transmitido s̃(t) - pulso quadrado/retangular.
        
        Parâmetros:
        -----------
        delta_t : float
            Largura do pulso δt em segundos.
        
        Retorna:
        --------
        dict
            Dicionário contendo:
            - 'delta_t': float - Largura do pulso δt em segundos
            - 't': ndarray - Vetor de tempo absoluto t ∈ [0, 5 × δt] com Nt = 10^5 amostras
            - 's_t': ndarray - Sinal do pulso transmitido (pulso quadrado)
            - 'fs': float - Frequência de amostragem
        """
        # Número de amostras
        Nt = int(1e5)  # 10^5 amostras

        # Intervalo de tempo: [0, 6 × δt] para garantir captura dos ecos
        tempo_maximo = 6 * delta_t

        # Vetor de tempo absoluto
        t = np.linspace(0, tempo_maximo, Nt)

        # Frequência de amostragem
        fs = Nt / tempo_maximo

        # Gerar pulso quadrado (retangular) com duração 1·delta_t
        # O pulso tem amplitude 1 durante [0, delta_t] e 0 fora deste intervalo
        s_t = np.where((t >= 0) & (t <= delta_t), 1.0, 0.0)
        
        return {
            'delta_t': delta_t,
            't': t,
            's_t': s_t,
            'fs': fs
        }
    
    def sinal_recebido(self, t, s_t, alfa_n, vn, tau_n, fc=None):
        """
        Calcula o sinal recebido r̃(t) conforme a equação (12):
        
        r̃(t) = Σ(n=1 a N) α_n * exp(-j2π[(f_c + v_n)τ_n - v_n*t]) * s̃(t - τ_n)
        
        Parâmetros:
        -----------
        t : ndarray
            Vetor de tempo absoluto (vem de gerar_pulso_transmitido)
        s_t : ndarray
            Sinal transmitido (vem de gerar_pulso_transmitido)
        alfa_n : ndarray
            Amplitudes dos N multipercursos (shape: (N,))
        vn : ndarray
            Deslocamento Doppler para cada caminho (shape: (N,))
        tau_n : ndarray
            Atraso temporal para cada caminho em segundos (shape: (N,))
        fc : float, optional
            Frequência de operação. Se None, usa self.frequencia_operacao
        
        Retorna:
        --------
        ndarray
            Sinal recebido complexo r̃(t) com mesma dimensão de t
        """
        if fc is None:
            fc = self.frequencia_operacao
        
        N = len(alfa_n)
        
        # Criar interpolação do sinal transmitido para permitir atrasos contínuos
        # Usar extrapolação constante fora do intervalo para t < 0 e t > t_max
        s_interp = interp1d(t, s_t, kind='linear', bounds_error=False, 
                           fill_value=(s_t[0], s_t[-1]))
        
        # Inicializar sinal recebido como array complexo
        r_t = np.zeros(len(t), dtype=complex)
        
        # Somar contribuição de cada multipercurso
        for n in range(N):
            # Sinal transmitido atrasado: s̃(t - τ_n)
            # Evitar índices negativos movendo o tempo
            t_atrasado = t - tau_n[n]
            
            # Interpolar o sinal transmitido nos tempos atrasados
            # Fora do intervalo, o sinal é considerado 0
            s_atrasado = np.zeros_like(t)
            mascara_valida = (t_atrasado >= t[0]) & (t_atrasado <= t[-1])
            s_atrasado[mascara_valida] = s_interp(t_atrasado[mascara_valida])
            
            # Fase complexa de cada multipercurso
            # Fase inicial: 2π(f_c + v_n)τ_n
            # Fase temporal: -2π*v_n*t
            # reduzir fase inicial módulo 2π para evitar perda de precisão
            fase_inicial = np.mod(2 * np.pi * (fc + vn[n]) * tau_n[n], 2 * np.pi)
            fase_temporal = -2 * np.pi * vn[n] * t
            fase_total = fase_inicial + fase_temporal
            
            # Fator complexo: exp(-j*fase_total) = exp(-j*fase_inicial) * exp(j*2π*v_n*t)
            fator_complexo = np.exp(-1j * fase_total)
            
            # Contribuição do n-ésimo caminho
            r_t += alfa_n[n] * fator_complexo * s_atrasado
        
        return r_t

    def calcular_sinal_recebido_from_potencias(self, t, delta_t, potencia_n, tau_n, vn, fc=None):
        """Convenience wrapper que aceita potências (α_n^2), converte para amplitudes e retorna r(t).

        Parâmetros:
        -----------
        t : ndarray
            Vetor de tempo absoluto
        delta_t : float
            Duração elementar do pulso (δt)
        potencia_n : ndarray
            Vetor de potências por caminho (frações lineares)
        tau_n : ndarray
            Atrasos por caminho
        vn : ndarray
            Desvios Doppler por caminho
        fc : float, optional
            Frequência de operação

        Retorna:
        --------
        ndarray
            Sinal recebido complexo r̃(t)
        """
        amplitudes = np.sqrt(np.asarray(potencia_n, dtype=float))
        s_t = self.pulso_transmitido(t, delta_t)
        return self.sinal_recebido(t=t, s_t=s_t, alfa_n=amplitudes, vn=vn, tau_n=tau_n, fc=fc)

    def gerar_vetor_tempo(self, delta_t, num_amostras=int(1e5)):
        """Gera vetor de tempo absoluto de 0 até 6·delta_t com num_amostras pontos."""
        tempo_maximo = 6 * delta_t
        t = np.linspace(0, tempo_maximo, int(num_amostras))
        fs = int(num_amostras) / tempo_maximo
        return t, fs

    def pulso_transmitido(self, t, delta_t):
        """Gera pulso retangular unitário de duração 1·delta_t sobre o vetor t."""
        t = np.asarray(t)
        s_t = np.where((t >= 0) & (t <= delta_t), 1.0, 0.0)
        return s_t

    def calcular_sinal_recebido(self, t, delta_t, alfa_n, tau_n, vn, fc=None):
        """Convenience wrapper que gera o pulso e retorna r_t conforme Eq.(12)."""
        # gerar pulso
        s_t = self.pulso_transmitido(t, delta_t)
        # alfa_n are amplitudes (complex or real), vn and tau_n provided
        return self.sinal_recebido(t=t, s_t=s_t, alfa_n=alfa_n, vn=vn, tau_n=tau_n, fc=fc)



