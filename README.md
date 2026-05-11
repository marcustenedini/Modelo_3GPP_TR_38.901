# Trabalho 1 - Simulacao de canal

## Visao geral
Este repositorio concentra scripts para gerar variaveis de canal, sinais e graficos de propagacao para cenarios UMA, UMI e Indoor. Os resultados sao gravados em pastas dentro de resultados/ e resultados_18_casos/.

## Scripts e utilidade
- [simular_cenarios.py](simular_cenarios.py): executa UMA/UMI/Indoor com parametros padrao, gera sinais, estatisticas e graficos por cenario.
- [simular_18_casos.py](simular_18_casos.py): executa 18 casos (3 cenarios x 3 perfis x LoS/NLoS) e salva dados + graficos por caso.
- [plot_probabilidade_los.py](plot_probabilidade_los.py): plota a curva P(LoS) vs distancia 2D para os 3 cenarios.
- [plotagem.py](plotagem.py): funcoes de plotagem reutilizaveis (doppler, PDP, AoA, autocorrelacao, espalhamento temporal).
- [simulation.py](simulation.py): classe principal de simulacao do canal e geracao de sinais/estatisticas.
- [models.py](models.py): classes de entidade (BaseStation e UserTerminal).
- [channel_params.py](channel_params.py): classes de parametros de larga escala para UMA, UMI e Indoor.
- [sim_enviroment.py](sim_enviroment.py): modulo de reexportacao para facilitar imports.

## Classes e metodos
### BaseStation
- `__init__`, `__str__`
- `x` (getter/setter), `y` (getter/setter)
- `altura` (getter/setter)
- `altura_baseStation` (getter/setter)

### UserTerminal
- `__init__`, `__str__`
- `x` (getter/setter), `y` (getter/setter)
- `altura` (getter/setter)
- `altura_userTerminal` (getter/setter)
- `definir_direcao_por_angulo()`
- `definir_direcao_aleatoria()`

### Simulacao
- `__init__`, `__str__`
- `distancia_eixo_x()`, `distancia_eixo_y()`, `distancia_eixo_z()`
- `atualizar_distancia_2d()`, `calcular_distancia_2d()`
- `calcular_angulo_azimute()`, `calcular_angulo_elevacao()`
- `angulos_azimute_saida_chegada()`, `angulos_elevacao_saida_chegada()`
- `obter_potencias()`, `gerar_angulos_azimute_chegada()`, `gerar_angulos_elevacao_chegada()`
- `calcular_espalhamento_angular_rms()`
- `calcular_variaveis_canal()`, `gerar_variaveis_canal()`
- `distribuicao_exponencial_atrasos()`
- `potencia_multipercursos()`
- `direcoes_chegada_azimutal()`, `direcoes_chegada_elevacao()`, `direcoes_chegada()`
- `desvio_dopler()`, `calcular_desvios_doppler()`
- `calcular_autocorrelacao_canal()`, `calcular_autocorrelacao_frequencia()`, `calcular_autocorrelacao_tempo()`
- `calcular_fases_multipercurso()`
- `gerar_pulso_transmitido()`
- `sinal_recebido()`
- `calcular_sinal_recebido_from_potencias()`
- `gerar_vetor_tempo()`
- `pulso_transmitido()`
- `calcular_sinal_recebido()`

### Parametros_Larga_Escala_UMA
- `__init__`
- `c_hut()`
- `calcular_probabilidade_LoS()`, `calcular_LoS()`
- `espalhamento_atraso()`
- `espalhamento_azimutal_saida()`, `espalhamento_azimutal_entrada()`
- `espalhamento_elevacao_chegada()`, `espalhamento_elevacao_saida()`
- `fator_rice()`
- `limitar_espalhamento_azimutal()`, `limitar_espalhamento_elevacao()`
- `fator_proporcionalidade()`
- `cluster()`
- `shadow_fading()`

### Parametros_larga_escala_UMI
- `__init__`
- `calcular_probabilidade_LoS()`, `calcular_LoS()`
- `espalhamento_atraso()`
- `espalhamento_azimutal_saida()`, `espalhamento_azimutal_entrada()`
- `espalhamento_elevacao_chegada()`, `espalhamento_elevacao_saida()`
- `fator_rice()`
- `limitar_espalhamento_azimutal()`, `limitar_espalhamento_elevacao()`
- `fator_proporcionalidade()`
- `cluster()`
- `shadow_fading()`

### Parametros_larga_escala_Indoor_Open_Office
- `__init__`
- `LoS()`, `calcular_LoS()`
- `espalhamento_atraso()`
- `espalhamento_azimutal_saida()`, `espalhamento_azimutal_entrada()`
- `espalhamento_elevacao_chegada()`, `espalhamento_elevacao_saida()`
- `fator_rice()`
- `fator_proporcionalidade()`
- `cluster()`
- `shadow_fading()`

## Exemplos de graficos
![Curva de probabilidade de LoS](docs/curva_probabilidade_los.png)

### UMI - sobrevivencia (LoS)
![Espalhamento temporal (UMI sobrevivencia LoS)](docs/umi_sobrevivencia/los/espalhamento_temporal.png)
![Espectro Doppler (UMI sobrevivencia LoS)](docs/umi_sobrevivencia/los/espectro_doppler.png)
![PDP (UMI sobrevivencia LoS)](docs/umi_sobrevivencia/los/potencia_multipercurso_vs_atraso.png)
![Espectros angulares AoA (UMI sobrevivencia LoS)](docs/umi_sobrevivencia/los/espectros_angulares_aoa.png)
![Autocorrelacao de coerencia (UMI sobrevivencia LoS)](docs/umi_sobrevivencia/los/autocorrelacao_coerencia.png)

### UMI - sobrevivencia (NLoS)
![Espalhamento temporal (UMI sobrevivencia NLoS)](docs/umi_sobrevivencia/nlos/espalhamento_temporal.png)
![Espectro Doppler (UMI sobrevivencia NLoS)](docs/umi_sobrevivencia/nlos/espectro_doppler.png)
![PDP (UMI sobrevivencia NLoS)](docs/umi_sobrevivencia/nlos/potencia_multipercurso_vs_atraso.png)
![Espectros angulares AoA (UMI sobrevivencia NLoS)](docs/umi_sobrevivencia/nlos/espectros_angulares_aoa.png)
![Autocorrelacao de coerencia (UMI sobrevivencia NLoS)](docs/umi_sobrevivencia/nlos/autocorrelacao_coerencia.png)

## Saidas geradas
- resultados/: saidas do script [simular_cenarios.py](simular_cenarios.py) e curva de LoS.
- resultados_18_casos/: saidas do script [simular_18_casos.py](simular_18_casos.py).
