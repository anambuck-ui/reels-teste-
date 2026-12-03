"""Vídeo 20261201_113619: "Sua mãe mora com você e você é casado". Três versões com começos diferentes.
Corta o "clique em Saiba Mais" (é chamada de anúncio, não tem botão no orgânico), o "não entra nesta" (tropeço)
e o fecho "verificar se sua mãe tem direito"."""
SRC = '/mnt/user-data/uploads/20261201_113619.mp4'
DESTAQUE = {11, 15, 27, 28, 30, 82, 94, 103, 104, 105, 133, 134, 137, 141, 142, 174, 189}
MAPA = {'Loas.': 'LOAS.', 'percata': 'per capita.'}
CORRIGE_IDX = {112: 'O', 134: 'solteiros.', 135: 'Você', 137: 'casado,', 167: 'Você', 190: ''}

SITU = (0.56, 13.10, 0)  # antes 0.85: comia o "S" do "Sua"
NAO = (13.13, 16.893, 1)
APRES_CTA = (16.893, 30.70, 0)
CTA_SO = (21.18, 30.70, 0)
EXPL1 = (30.90, 50.37, 1)
RENDA = (44.15, 50.37, 0)
EXPL2 = (51.20, 62.38, 0)
CASADO = [(62.70, 65.23, 1), (68.20, 72.19, 1)]  # antes 64.95: cortava no meio da fala
COMENT = (82.12, 92.14, 0)  # antes 82.10: sobrava o fim do "ou"

FIM = [('comente.png', ('i', 168, -0.05), ('u', 179, 0.2)), ('simulador.png', ('i', 183, -0.1), 'fim')]
VARS = {
    # ordem da gravação, com a apresentação
    'v1': {'manter': [SITU, NAO, APRES_CTA, EXPL1, EXPL2] + CASADO + [COMENT], 'saida': 'casado_v1_ordem_original.mp4',
           'placas': [('manchete1.png', 0.0, ('u', 26, 0.4)), ('siga.png', ('i', 48, -0.05), ('u', 73, 0.3)),
                      ('quem.png', ('i', 112, -0.05), ('i', 135, -0.15)), ('casado.png', ('i', 135, -0.05), ('u', 147, 0.4))] + FIM},
    # começa pela conclusão, sem a apresentação
    'v2': {'manter': CASADO + [SITU, NAO, CTA_SO, EXPL1, EXPL2, COMENT], 'saida': 'casado_v2_comeca_pela_conclusao.mp4',
           'corrige': {48: 'Se', 0: 'Sua'},
           'placas': [('manchete2.png', 0.0, ('u', 147, 0.4)), ('siga.png', ('i', 48, -0.05), ('u', 73, 0.3)),
                      ('quem.png', ('i', 112, -0.05), ('u', 134, 0.3))] + FIM},
    # curta: começa por "a sua renda não compõe o núcleo familiar da sua mãe"
    'v3': {'manter': [RENDA, SITU, NAO, EXPL2] + CASADO + [COMENT], 'saida': 'casado_v3_curta_comeca_pela_renda.mp4',
           'corrige': {101: 'A'},
           'placas': [('manchete3.png', 0.0, ('u', 111, 0.4)), ('siga.png', 0.8, ('u', 111, 0.4)),
                      ('quem.png', ('i', 112, -0.05), ('i', 135, -0.15)), ('casado.png', ('i', 135, -0.05), ('u', 147, 0.4))] + FIM},
    # 03/12 20h30: V2 pra reel normal. Sai o "Se sua mãe é maior de 65 anos de idade e ela mora com você e você é
    # casado ou vive em uma união estável" (a regra da casa é "65 anos ou mais"): fica "Olha só, a sua renda não compõe
    # o núcleo familiar da sua mãe". Legenda: sem o "Meu" solto e com "E se você ainda não me segue".
    'v2b': {'manter': CASADO + [SITU, NAO, CTA_SO, (30.90, 31.83, 1), (44.15, 50.37, 0), (51.20, 62.38, 1), COMENT],
            'saida': 'casado_v2b.mp4',
            'corrige': {0: 'Sua', 15: 'renda,', 37: '', 47: 'E', 48: 'se', 64: 'seguir', 65: 'para', 135: 'Você,'},
            'placas': [('manchete2.png', 0.0, ('u', 147, 0.4)), ('siga.png', ('i', 47, -0.05), ('u', 73, 0.3)),
                       ('quem.png', ('i', 112, -0.05), ('u', 134, 0.3))] + FIM},
}


def fazer_placas(M, pasta):
    BRANCO, AMARELO = M.BRANCO, M.AMARELO
    CINZA = (214, 222, 240)
    pl = f'{pasta}/placas'
    M.caixa_manchete('BPC LOAS', [('FILHO CASADO', BRANCO), ('ENTRA NA CONTA', AMARELO), ('DA MÃE?', BRANCO)], f'{pl}/manchete1.png', y_centro=1185, tam=86)
    M.caixa_manchete('BPC LOAS', [('FILHO CASADO', BRANCO), ('NÃO ENTRA', AMARELO), ('NA CONTA DA MÃE', BRANCO)], f'{pl}/manchete2.png', y_centro=1185, tam=86)
    M.caixa_manchete('BPC LOAS', [('A RENDA DO', BRANCO), ('FILHO CASADO', AMARELO), ('NÃO ENTRA', BRANCO)], f'{pl}/manchete3.png', y_centro=1185, tam=86)
    M.placa([('QUEM ENTRA NA CONTA', 'ExtraBold', 46, AMARELO), ('MARIDO OU ESPOSA', 'Black', 70, BRANCO),
             ('FILHOS SOLTEIROS', 'Black', 70, BRANCO)], f'{pl}/quem.png', rodape='que moram na mesma casa')
    M.placa([('FILHO CASADO', 'Black', 84, BRANCO), ('NÃO ENTRA', 'Black', 84, AMARELO)], f'{pl}/casado.png',
            rodape='Portaria Conjunta MDS/INSS nº 34/2025, art. 7º')
    M.placa([('NO LINK DA BIO', 'ExtraBold', 46, AMARELO), ('SIMULADOR', 'Black', 100, BRANCO),
             ('DO BPC', 'Black', 100, BRANCO)], f'{pl}/simulador.png')
    M.pilula('@anamarabuck', '+ Seguir', f'{pl}/siga.png')
    M.pilula('Deixe sua dúvida aqui', 'Comentar', f'{pl}/comente.png')
