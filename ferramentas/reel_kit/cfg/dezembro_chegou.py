"""Vídeo 20261201_114452: "Dezembro chegou" (conversão). Corta a frase "não existe razão para esse indeferimento"
e o fecho "não deixa entrar 2027 sem você conseguir esse benefício" (cara de promessa)."""
SRC = '/mnt/user-data/uploads/20261201_114452.mp4'
DESTAQUE = {0, 6, 22, 27, 28, 29, 36, 37, 61, 63, 66, 127, 162}
CORRIGE_IDX = {97: ''}  # o "Se" que começa a frase cortada
MAPA = {'Desenho': 'Dezembro', 'previdencialista.': 'previdenciarista.', 'Loas': 'LOAS', 'Link': 'link', 'Bio': 'bio'}

GANCHO = [(0.80, 3.183, 0, False), (3.183, 24.42, 0)]
APRESENTA = (24.57, 29.00, 1)
CONSELHO = (29.00, 49.70, 0)
SIMULADOR = (58.25, 82.45, 1)

PLACAS = [('manchete.png', 0.0, ('u', 27, 0.4)), ('siga.png', 1.4, 8.0),
          ('conselho.png', ('i', 61, -0.05), ('u', 79, 0.3)),
          ('simulador.png', ('i', 120, -0.05), ('u', 135, 0.3)),
          ('comente.png', ('i', 160, -0.05), 'fim')]
VARS = {
    'com': {'manter': GANCHO + [APRESENTA, CONSELHO, SIMULADOR], 'placas': PLACAS, 'saida': 'dezembro_com_apresentacao.mp4'},
    'sem': {'manter': GANCHO + [(29.04, 49.70, 1), (58.25, 82.45, 0)], 'placas': PLACAS, 'saida': 'dezembro_sem_apresentacao.mp4'},
    # 03/12 9h34: teste A x B da chamada do simulador. A fala do simulador ("Lá no link da bio tem um simuladorzinho...
    # Lá tem toda a orientação.", 58.25-75.13) vem logo depois do gancho; o pedido de comentário (75.13-82.45) fica no fim.
    # O par dele é o 'sem' (simulador no fim).
    'sim_inicio': {'manter': GANCHO + [(58.25, 75.13, 1), (29.04, 49.70, 0), (75.13, 82.45, 1)], 'placas': PLACAS,
                   'saida': 'dezembro_simulador_no_inicio.mp4'},
}


def fazer_placas(M, pasta):
    BRANCO, AMARELO = M.BRANCO, M.AMARELO
    CINZA = (214, 222, 240)
    M.caixa_manchete('BPC LOAS', [('MAIS UM ANO', BRANCO), ('SEM O BENEFÍCIO', AMARELO), ('DA SUA MÃE?', BRANCO)],
                     f'{pasta}/placas/manchete.png', y_centro=1185, tam=86)
    M.placa([('O CONSELHO', 'ExtraBold', 46, AMARELO), ('PROCURE UM', 'Black', 78, BRANCO),
             ('PROFISSIONAL', 'Black', 78, BRANCO), ('DE CONFIANÇA', 'Black', 78, BRANCO)], f'{pasta}/placas/conselho.png')
    M.placa([('NO LINK DA BIO', 'ExtraBold', 46, AMARELO), ('SIMULADOR', 'Black', 100, BRANCO),
             ('DO BPC', 'Black', 100, BRANCO)], f'{pasta}/placas/simulador.png')
    M.pilula('@anamarabuck', '+ Seguir', f'{pasta}/placas/siga.png')
    M.pilula('Deixe sua dúvida aqui', 'Comentar', f'{pasta}/placas/comente.png')
