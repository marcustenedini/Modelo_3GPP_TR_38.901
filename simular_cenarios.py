import json
import os
from datetime import datetime

import numpy as np

from channel_params import (
    Parametros_Larga_Escala_UMA,
    Parametros_larga_escala_UMI,
    Parametros_larga_escala_Indoor_Open_Office,
)
from models import BaseStation, UserTerminal
from plotagem import (
    plotar_autocorrelacoes,
    plotar_espectro_doppler,
    plotar_espectros_angulares,
    plotar_espalhamento_temporal,
    plotar_pdp,
)
from simulation import Simulacao


def gerar_pasta_saida(base_dir, scenario, run_id):
    base_name = f'{scenario}_{run_id}'
    out_dir = os.path.join(base_dir, base_name)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
        return out_dir

    suffix = 1
    while True:
        candidate = f'{out_dir}_{suffix:02d}'
        if not os.path.exists(candidate):
            os.makedirs(candidate, exist_ok=True)
            return candidate
        suffix += 1


#def amostrar_fator_rice(fator_rice_val):
#    if fator_rice_val is None:
#        return None
#    if isinstance(fator_rice_val, (tuple, list, np.ndarray)):
#        return float(fator_rice_val[0])
#    return float(fator_rice_val)


#def resolver_los(parametros, simulacao):
#    if hasattr(parametros, 'calcular_LoS'):
#        return parametros.calcular_LoS()
#    if hasattr(parametros, 'LoS'):
#        prob_los = parametros.LoS(simulacao)
#        return np.random.random() < prob_los
#    raise AttributeError('Cenario precisa implementar calcular_LoS ou LoS')


def executar_cenario(config, run_id, base_out_dir):
    scenario = config['name']
    bs_height = config['bs_height']
    min_dist = config.get('min_dist', 0.0)
    dist = config.get('dist', min_dist)
    if dist < min_dist:
        dist = min_dist
    ut_height = config.get('ut_height', 1.5)
    fc = config.get('fc', 3e9)
    n_caminhos = config.get('N', 100)
    delta_t = config.get('delta_t', 100e-9)

    velocidade_kmh = config.get('ut_speed_kmh', 3.0)
    velocidade_ms = velocidade_kmh * 1000.0 / 3600.0

    base = BaseStation(altura_baseStation=bs_height, x_baseStation=0, y_baseStation=0)
    user = UserTerminal(
        altura_userTerminal=ut_height,
        x_userTerminal=dist,
        y_userTerminal=0.0,
        velocidade_m_s=velocidade_ms,
    )
    user.definir_direcao_aleatoria()
        
    sim = Simulacao(frequencia_operacao=fc, baseStation=base, userTerminal=user)
    parametros = config['param_class'](sim)

    los = parametros.calcular_LoS()
    variaveis = sim.gerar_variaveis_canal(cenario=parametros, los=los)

    sigma_tal = variaveis['espalhamento_atraso']
    fator_prop = parametros.fator_proporcionalidade(los)
    r_tal = fator_prop

    tau_n = sim.distribuicao_exponencial_atrasos(r_tal=r_tal, sigma_tal=sigma_tal, N=n_caminhos)

    k = variaveis['fator_rice']

    sigma_fading = variaveis.get('shadow_fading_sigma_db')
    potencia_n = sim.potencia_multipercursos(
        N=n_caminhos,
        K=k,
        sigma_fading=sigma_fading,
        LoS=los,
        r_tal=r_tal,
        sigma_tal=sigma_tal,
    )

    espalhamento_az = variaveis['espalhamento_azimutal_entrada']
    phi_n = sim.direcoes_chegada_azimutal(
        N=n_caminhos,
        LoS=los,
        espalhamento_azimutal_chegada=espalhamento_az,
        alfa_n_2=potencia_n,
    )

    espalhamento_el = variaveis['espalhamento_elevacao_chegada']
    theta_n = sim.direcoes_chegada_elevacao(
        N=n_caminhos,
        LoS=los,
        espalhamento_elevacao_chegada=espalhamento_el,
        alfa_n_2=potencia_n,
    )

    r_n = sim.direcoes_chegada(direcoes_chegada_azimutal=phi_n, direcoes_chegada_elevacao=theta_n)
    vrx = user.vrx * user.velocidade_m_s  # Apply speed only for Doppler calculation
    vn = sim.desvio_dopler(vrx=vrx, rn=r_n, fc=sim.frequencia_operacao, c=sim.velocidade_da_luz)

    pulso = sim.gerar_pulso_transmitido(delta_t=delta_t)
    t = pulso['t']
    s_t = pulso['s_t']

    r_t = sim.calcular_sinal_recebido_from_potencias(
        t=t,
        delta_t=delta_t,
        potencia_n=potencia_n,
        tau_n=tau_n,
        vn=vn,
        fc=sim.frequencia_operacao,
    )

    delta_f_min = config.get('delta_f_min', 1.0)
    delta_f_max = config.get('delta_f_max', 1e10)
    if delta_f_min <= 0:
        delta_f_min = 1.0
    delta_f = np.logspace(np.log10(delta_f_min), np.log10(delta_f_max), 1000)
    delta_t_corr = np.logspace(-6, 0, 2000)

    r_f = sim.calcular_autocorrelacao_frequencia(delta_f, potencia_n, tau_n)
    r_t_corr = sim.calcular_autocorrelacao_tempo(delta_t_corr, potencia_n, vn)

    out_dir = gerar_pasta_saida(base_out_dir, scenario, run_id)

    plotar_espectro_doppler(vn, potencia_n, fname=os.path.join(out_dir, 'espectro_doppler.png'))
    plotar_espalhamento_temporal(
        t,
        s_t,
        r_t,
        delta_t=delta_t,
        sigma_tau=sigma_tal,
        fname=os.path.join(out_dir, 'espalhamento_temporal.png'),
    )
    plotar_pdp(
        tau_n,
        potencia_n,
        N=n_caminhos,
        los=los,
        K=k,
        fname=os.path.join(out_dir, 'potencia_multipercurso_vs_atraso.png'),
    )
    plotar_espectros_angulares(
        sim,
        phi_n,
        theta_n,
        potencia_n,
        los,
        fname=os.path.join(out_dir, 'espectros_angulares_aoa.png'),
    )
    max_doppler = float(np.max(np.abs(vn))) if vn.size else 0.0
    plotar_autocorrelacoes(
        delta_f,
        r_f,
        delta_t_corr,
        r_t_corr,
        scenario,
        sigma_tal,
        max_doppler,
        velocidade_ms,
        fname=os.path.join(out_dir, 'autocorrelacao_coerencia.png'),
    )

    def salvar_csv_1d(fname, valores, header):
        dados = np.asarray(valores)
        if np.iscomplexobj(dados):
            dados = np.column_stack((dados.real, dados.imag))
            header = f'{header}_real,{header}_imag'
        np.savetxt(fname, dados, delimiter=',', header=header, comments='')

    def salvar_csv_2d(fname, valores, header):
        dados = np.asarray(valores)
        np.savetxt(fname, dados, delimiter=',', header=header, comments='')

    salvar_csv_1d(os.path.join(out_dir, 't.csv'), t, 't')
    salvar_csv_1d(os.path.join(out_dir, 's_t.csv'), s_t, 's_t')
    salvar_csv_1d(os.path.join(out_dir, 'r_t.csv'), r_t, 'r_t')
    salvar_csv_1d(os.path.join(out_dir, 'tau_n.csv'), tau_n, 'tau_n')
    salvar_csv_1d(os.path.join(out_dir, 'potencia_n.csv'), potencia_n, 'potencia_n')
    salvar_csv_1d(os.path.join(out_dir, 'phi_n.csv'), phi_n, 'phi_n')
    salvar_csv_1d(os.path.join(out_dir, 'theta_n.csv'), theta_n, 'theta_n')
    salvar_csv_2d(os.path.join(out_dir, 'r_n.csv'), r_n, 'r_n_x,r_n_y,r_n_z')
    salvar_csv_1d(os.path.join(out_dir, 'vn.csv'), vn, 'vn')
    salvar_csv_1d(os.path.join(out_dir, 'delta_f.csv'), delta_f, 'delta_f')
    salvar_csv_1d(os.path.join(out_dir, 'r_f.csv'), r_f, 'r_f')
    salvar_csv_1d(os.path.join(out_dir, 'delta_t_corr.csv'), delta_t_corr, 'delta_t_corr')
    salvar_csv_1d(os.path.join(out_dir, 'r_t_corr.csv'), r_t_corr, 'r_t_corr')

    metadata = {
        'scenario': scenario,
        'run_id': run_id,
        'base_station': {'x': 0.0, 'y': 0.0, 'altura': bs_height},
        'user_terminal': {
            'x': dist,
            'y': 0.0,
            'altura': ut_height,
            'velocidade_kmh': velocidade_kmh,
            'velocidade_ms': velocidade_ms,
        },
        'fc_hz': sim.frequencia_operacao,
        'delta_t_s': delta_t,
        'N': n_caminhos,
        'los': bool(los),
        'sigma_tau': sigma_tal,
        'fator_rice_linear': k,
        'shadow_fading_sigma_db': sigma_fading,
        'fator_proporcionalidade': fator_prop,
    }

    resumo_linhas = [
        f'scenario: {scenario}',
        f'run_id: {run_id}',
        f'fc_hz: {sim.frequencia_operacao}',
        f'delta_t_s: {delta_t}',
        f'sigma_tau_s: {sigma_tal}',
        f'ut_speed_kmh: {velocidade_kmh}',
        f'ut_speed_ms: {velocidade_ms}',
        f'k_rice_linear: {k}',
        f'r_tal: {r_tal}',
        f'shadow_fading_sigma_db: {sigma_fading}',
        f'los: {bool(los)}',
        f'N: {n_caminhos}',
        f'dist_m: {dist}',
        f'bs_height_m: {bs_height}',
        f'ut_height_m: {ut_height}',
    ]
    with open(os.path.join(out_dir, 'resumo_parametros.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(resumo_linhas))
    with open(os.path.join(out_dir, 'config.json'), 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=True)

    print(f'[OK] {scenario} -> {out_dir}')


def main():
    base_out_dir = os.path.join(os.getcwd(), 'resultados')
    os.makedirs(base_out_dir, exist_ok=True)

    run_id = datetime.now().strftime('%Y%m%d_%H%M%S')

    cenarios = [
        {
            'name': 'UMA',
            'param_class': Parametros_Larga_Escala_UMA,
            'bs_height': 25.0,
            'min_dist': 35.0,
            'dist': 100.0,
            'ut_height': 1.5,
            'ut_speed_kmh': 10.0,
        },
        {
            'name': 'UMI',
    
            'param_class': Parametros_larga_escala_UMI,
            'bs_height': 10.0,
            'min_dist': 10.0,
            'dist': 100.0,
            'ut_height': 1.5,
            'ut_speed_kmh': 10.0,
        },
        {
            'name': 'Indoor',
            'param_class': Parametros_larga_escala_Indoor_Open_Office,
            'bs_height': 3.0,
            'min_dist': 0.0,
            'dist': 40.0,
            'ut_height': 1.5,
            'ut_speed_kmh': 10.0,
        },
    ]

    for config in cenarios:
        executar_cenario(config, run_id, base_out_dir)


if __name__ == '__main__':
    main()
