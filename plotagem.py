import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def plotar_espectro_angular_polar(ax, angulos_deg, potencias, titulo, sigma_texto):
    angulos_deg = np.asarray(angulos_deg, dtype=float)
    potencias = np.asarray(potencias, dtype=float)

    potencias_plot = np.clip(potencias, np.finfo(float).tiny, None)
    theta = np.radians(angulos_deg)

    ax.set_theta_zero_location('E')
    ax.set_theta_direction(-1)
    ax.set_title(titulo, fontsize=12, fontweight='bold', pad=18)

    ax.set_yscale('log')
    max_potencia = np.max(potencias_plot)
    min_potencia = np.min(potencias_plot)
    if min_potencia == max_potencia:
        min_potencia = max_potencia / 100.0

    potencia_min_plot = max(min_potencia / 10.0, 1e-6)
    ax.set_rlim(potencia_min_plot, max_potencia * 1.1)

    ticks = [1e-3, 1e-2, 1e-1, 1]
    ticks = [tick for tick in ticks if potencia_min_plot <= tick <= max_potencia * 1.1]
    if ticks:
        ax.set_yticks(ticks)
        ax.set_yticklabels([rf'$10^{{{int(np.log10(tick))}}}$' for tick in ticks], fontsize=9)

    ax.set_thetagrids(np.arange(0, 360, 45))
    ax.grid(True, alpha=0.35, linestyle='--')

    for angulo, potencia in zip(theta, potencias_plot):
        ax.plot([angulo, angulo], [potencia_min_plot, potencia], color='black', linewidth=1.0)
    ax.scatter(theta, potencias_plot, color='black', s=16, zorder=3)

    ax.text(
        0.05,
        0.08,
        sigma_texto,
        transform=ax.transAxes,
        fontsize=10,
        ha='left',
        va='bottom',
        bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.9),
    )


def plotar_espectro_doppler(vn, potencias, fname):
    vn = np.asarray(vn, dtype=float)
    potencias = np.asarray(potencias, dtype=float)

    potencias_plot = np.clip(potencias, np.finfo(float).tiny, None)

    fig, ax = plt.subplots(figsize=(10, 6))
    markerline, stemlines, baseline = ax.stem(vn, potencias_plot, basefmt=' ')
    stemlines.set_color('black')
    stemlines.set_linewidth(1.2)
    markerline.set_marker('^')
    markerline.set_markerfacecolor('black')
    markerline.set_markeredgecolor('black')
    markerline.set_markersize(6)

    ax.set_yscale('log')
    ax.set_ylim(1e-5, max(1e-2, np.max(potencias_plot) * 1.2))

    ax.set_xlabel('Dominio de Desvio Doppler - nu (Hz)', fontsize=12)
    ax.set_ylabel('Espectro Doppler', fontsize=12)
    ax.set_title('Desvios Doppler', fontsize=14, fontweight='bold')

    ax.grid(True, which='both', linestyle='--', color='gray', alpha=0.5)
    max_v = max(15, int(np.ceil(np.max(np.abs(vn)))))
    ticks = list(range(-max_v, max_v + 1, max(1, max_v // 7)))
    ax.set_xticks(ticks)

    plt.tight_layout()
    plt.savefig(fname, dpi=300, bbox_inches='tight')
    plt.close(fig)


def plotar_espalhamento_temporal(t, s_t, r_t, delta_t, sigma_tau, fname):
    fig, ax = plt.subplots(figsize=(8, 6))

    ax.plot(t, s_t, color='blue', label='Sinal Transmitido', linewidth=2)
    ax.plot(t, np.abs(r_t), color='red', label='Sinal Recebido', linewidth=1.5)

    ax.set_ylim(0, 1.2)
    ax.set_xlabel('Tempo absoluto - t (s)', fontsize=12)
    ax.set_ylabel(r'$|\tilde{r}(t)|$', fontsize=12)

    ticks_pos = [i * delta_t for i in range(0, 6)]
    ticks_labels = ['0', r'$\delta t$', r'$2\delta t$', r'$3\delta t$', r'$4\delta t$', r'$5\delta t$']
    ax.set_xticks(ticks_pos)
    ax.set_xticklabels(ticks_labels)

    bw = 1.0 / delta_t
    sigma_ns = sigma_tau * 1e9
    ax.set_title(
        f'Sinal Recebido, dt = {delta_t:.0e} s, B_w ~= {bw:.0e} Hz, sigma_tau ~= {sigma_ns:.1f} ns'
    )

    ax.grid(True, linestyle='--', alpha=0.4)
    ax.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig(fname, dpi=300, bbox_inches='tight')
    plt.close(fig)


def plotar_pdp(tau_n, potencia_n, N, los, K, fname):
    tau_n_us = tau_n * 1e6
    potencia_linear = potencia_n

    fig, ax = plt.subplots(figsize=(12, 6))
    markerline, stemlines, baseline = ax.stem(tau_n_us, potencia_linear, basefmt=' ')
    markerline.set_markerfacecolor('black')
    markerline.set_markeredgecolor('black')
    markerline.set_markersize(8)
    stemlines.set_linewidth(2)
    stemlines.set_color('black')

    ax.set_yscale('log')
    ax.set_xlabel('Dominio de Atraso - tau (us)', fontsize=12, fontweight='bold')
    ax.set_ylabel('PDP (Potencia Linear)', fontsize=12, fontweight='bold')
    ax.set_title(f'Potencia Multipercurso vs Atraso (N={N}, LoS={los})', fontsize=14, fontweight='bold')

    ax.grid(True, which='both', alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)

    los_str = 'LoS' if los else 'NLOS'
    k_str = f'{K:.1f}' if K is not None else 'N/A'
    info_text = f'LoS: {los_str}\nK = {k_str}\nN = {N}'
    ax.text(
        0.98,
        0.97,
        info_text,
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment='top',
        horizontalalignment='right',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
    )

    plt.tight_layout()
    plt.savefig(fname, dpi=300, bbox_inches='tight')
    plt.close(fig)


def plotar_espectros_angulares(sim, phi_n, theta_n, potencia_n, los, fname):
    sigma_phi = sim.calcular_espalhamento_angular_rms(phi_n, potencia_n)
    sigma_theta = sim.calcular_espalhamento_angular_rms(theta_n, potencia_n)

    fig, axes = plt.subplots(1, 2, figsize=(14, 7), subplot_kw={'projection': 'polar'})
    fig.suptitle(f'Direcoes de Chegada - {"LoS" if los else "NLOS"}', fontsize=18, fontweight='bold', y=0.98)

    plotar_espectro_angular_polar(
        axes[0],
        phi_n,
        potencia_n,
        'Espectro Angular de Potencia (Azimute)',
        rf'$\sigma_{{phi, AoA}} = {sigma_phi:.2f}^\circ$',
    )
    plotar_espectro_angular_polar(
        axes[1],
        theta_n,
        potencia_n,
        'Espectro Angular de Potencia (Elevacao)',
        rf'$\sigma_{{theta, AoA}} = {sigma_theta:.2f}^\circ$',
    )

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(fname, dpi=300, bbox_inches='tight')
    plt.close(fig)


def plotar_autocorrelacoes(delta_f, r_f, delta_t, r_t, scenario, sigma_tau, max_doppler, v_rx, fname):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    bc_095 = None
    bc_08 = None
    idx_095 = np.where(r_f <= 0.95)[0]
    if idx_095.size > 0:
        bc_095 = delta_f[idx_095[0]]
    idx_08 = np.where(r_f <= 0.80)[0]
    if idx_08.size > 0:
        bc_08 = delta_f[idx_08[0]]

    axes[0].plot(delta_f, r_f, color='#0072BD', linewidth=2)
    axes[0].set_xscale('log')
    if bc_095 is not None:
        axes[0].axvline(bc_095, color='gray', linestyle='--', linewidth=2)
    if bc_08 is not None:
        axes[0].axvline(bc_08, color='gray', linestyle='--', linewidth=2)
    axes[0].axhline(0.95, color='gray', linestyle='-.', linewidth=1.5)
    axes[0].axhline(0.80, color='gray', linestyle='-.', linewidth=1.5)
    axes[0].set_xlim(1e0, 1e10)
    axes[0].set_ylim(0.2, 1.0)
    axes[0].set_xlabel(r'Desvio de Frequencia - $\kappa$ (Hz)', fontsize=12)
    axes[0].set_ylabel(r'$|\rho_{TT}(\kappa, 0)|$', fontsize=12)
    axes[0].grid(True, which='both', linestyle=':', alpha=0.6)

    sigma_ns = sigma_tau * 1e9
    bc_095_mhz = bc_095 / 1e6 if bc_095 is not None else None
    bc_08_mhz = bc_08 / 1e6 if bc_08 is not None else None
    bc_095_text = f'{bc_095_mhz:.2f}' if bc_095_mhz is not None else 'N/A'
    bc_08_text = f'{bc_08_mhz:.2f}' if bc_08_mhz is not None else 'N/A'
    axes[0].set_title(
        f'$B_C(\\rho_B=0.95)={bc_095_text}$ MHz, '
        f'$B_C(\\rho_B=0.8)={bc_08_text}$ MHz, '
        f'$\\sigma_\\tau={sigma_ns:.1f}$ ns',
        fontsize=10,
    )

    tc_095 = None
    tc_08 = None
    idx_095_t = np.where(r_t <= 0.95)[0]
    if idx_095_t.size > 0:
        tc_095 = delta_t[idx_095_t[0]]
    idx_08_t = np.where(r_t <= 0.80)[0]
    if idx_08_t.size > 0:
        tc_08 = delta_t[idx_08_t[0]]

    axes[1].plot(delta_t, r_t, color='#0072BD', linewidth=2)
    axes[1].set_xscale('log')
    if tc_095 is not None:
        axes[1].axvline(tc_095, color='gray', linestyle='--', linewidth=2)
    if tc_08 is not None:
        axes[1].axvline(tc_08, color='gray', linestyle='--', linewidth=2)
    axes[1].axhline(0.95, color='gray', linestyle='-.', linewidth=1.5)
    axes[1].axhline(0.80, color='gray', linestyle='-.', linewidth=1.5)
    axes[1].set_xlim(1e-6, 1e0)
    axes[1].set_ylim(0.3, 1.0)
    axes[1].set_xlabel(r'Desvio de Tempo - $\sigma$ (s)', fontsize=12)
    axes[1].set_ylabel(r'$|\rho_{TT}(0, \sigma)|$', fontsize=12)
    axes[1].grid(True, which='both', linestyle=':', alpha=0.6)

    tc_095_ms = tc_095 * 1000.0 if tc_095 is not None else np.nan
    tc_08_ms = tc_08 * 1000.0 if tc_08 is not None else np.nan
    titulo_tempo = (
        f'$T_C(\\rho_T=0.95)={tc_095_ms:.2f}$ ms, '
        f'$T_C(\\rho_T=0.8)={tc_08_ms:.2f}$ ms, '
        f'$\\max(\\nu_n)={max_doppler:.0f}$ Hz, '
        f'$v_{{rx}}={v_rx}$ m/s'
    )
    axes[1].set_title(titulo_tempo, fontsize=10)

    fig.suptitle(
        f'Estatisticas de Coerencia do Canal - Modelo {scenario}',
        fontsize=14,
        fontweight='bold',
        y=1.05,
    )
    plt.tight_layout()
    plt.savefig(fname, dpi=300, bbox_inches='tight')
    plt.close(fig)
