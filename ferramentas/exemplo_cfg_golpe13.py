"""Vídeo 20261221_113328 (21/12): golpe do 13º do BPC. Postar 21/12 às 16h.
Fora (refeito 21/12 15h20, pedido da Ana: a frase não pode ficar cortada): a frase inteira "É um benefício assistencial e paga apenas 10 rendas anuais" (31,2 a 38,3 s): o BPC paga 12 vezes no ano; a fala sai inteira."""
SRC = '/mnt/user-data/uploads/20261221_113328.mp4'
DESTAQUE = {5, 6, 7, 10, 11, 29, 46, 52, 79, 81, 96, 104, 112}
MAPA = {'Loas': 'LOAS', 'Loas.': 'LOAS.', 'previdencialista': 'previdenciarista', '13o': '13º', 'Sem': 'senha', 'segurar.': 'segurado.'}
CORRIGE_IDX = {0: '', 1: 'Atenção,'}

PLACAS = [('manchete.png', 0.0, ('u', 11, 0.3)),
          ('siga.png', ('i', 12, -0.05), ('u', 33, 0.3)),
          ('golpe.png', ('i', 64, -0.05), ('u', 93, 0.2)),
          ('naoclique.png', ('i', 111, -0.05), ('u', 116, 0.3)),
          ('compartilhe.png', ('i', 123, -0.05), 'fim')]
VARS = {
    'v1': {'manter': [(0.62, 9.02, 0), (9.02, 17.75, 1), (17.85, 31.20, 0), (38.30, 70.40, 1), (70.60, 73.40, 0)],
           'placas': PLACAS, 'saida': 'golpe13_v1.mp4'},
}


def fazer_placas(M, pasta):
    BRANCO, AMARELO = M.BRANCO, M.AMARELO
    M.caixa_manchete('BPC LOAS', [('CUIDADO COM O', BRANCO), ('GOLPE DO 13º', AMARELO)],
                     f'{pasta}/placas/manchete.png', y_centro=1185, tam=86)
    M.placa([('ALERTA', 'ExtraBold', 46, AMARELO), ('O BPC NÃO', 'Black', 78, BRANCO),
             ('PAGA 13º', 'Black', 78, BRANCO), ('MENSAGEM COM LINK É GOLPE', 'Black', 50, BRANCO)], f'{pasta}/placas/golpe.png')
    M.placa([('CUIDADO', 'ExtraBold', 46, AMARELO), ('NÃO CLIQUE', 'Black', 78, BRANCO),
             ('EM LINK', 'Black', 78, BRANCO), ('NEM PASSE SENHA', 'Black', 64, BRANCO)], f'{pasta}/placas/naoclique.png')
    M.pilula('@anamarabuck', '+ Seguir', f'{pasta}/placas/siga.png')
    M.pilula('Manda pra quem recebe o BPC', 'Enviar', f'{pasta}/placas/compartilhe.png')
